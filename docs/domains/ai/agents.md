---
title: Agents & Design de Tools
description: Como desenhar a superfície de um servidor MCP — nomeação por pergunta, granularidade, adapters e agrupamento por coesão.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ia-operacao-assistida / agents</span>
    <h1 class="dph-title">Agents &amp; Design de Tools</h1>
    <p class="dph-desc">A qualidade de um servidor MCP está quase toda na superfície que ele expõe. Nome, granularidade e formato de retorno determinam se o modelo acerta a chamada — e erro de schema aparece como erro do modelo, no lugar errado para depurar.</p>
    <div class="dph-badges">
      <span class="tech-badge">Tool design</span>
      <span class="tech-badge">Adapters</span>
      <span class="tech-badge">Python</span>
      <span class="tech-badge">Coesão</span>
    </div>
  </div>
</div>

[← Model Context Protocol](mcp.md) | [Diagnóstico Assistido →](rca.md)

---

## O que é um "agent" aqui

O termo carrega bagagem de framework. Num servidor MCP, um agent normalmente **não** é um processo separado, nem um pod sob demanda, nem um LLM com loop próprio.

É um **módulo que registra tools**. Agrupamento de código. Chamar uma tool executa uma função no mesmo processo.

```text
ai/
├── server.py                 # registra tudo, expõe SSE
└── agents/
    ├── troubleshoot.py       # diagnose_service, debug_pod_crash, search_logs
    ├── deploy.py             # deploy_status, diff_desired_vs_live, sync, rollback
    ├── sre.py                # what_changed, get_active_alerts, query_metrics
    └── security_scan.py      # scan_image, audit_rbac, check_admission_policies
```

!!! warning "Não transforme agrupamento em arquitetura"
    Modelar cada agent como processo custa orquestração, descoberta e rede para
    resolver um problema de organização de arquivo. O loop de raciocínio já
    existe: é o cliente. Seu servidor fornece capacidade, não cognição.

O critério de agrupamento é **coesão de dependência**: tudo que fala com GitOps num módulo, tudo que analisa repositório local em outro. Assim um grupo não arrasta a dependência do outro.

---

## Nomeie pela pergunta, não pela tecnologia

Esta é a decisão de maior impacto da página.

=== "Errado"

    ```text
    rollback_argocd_app
    rollback_flux_kustomization
    get_argocd_sync_status
    ```

    O nome vaza o fornecedor para **todo** chamador — inclusive para o modelo,
    que passa a raciocinar em termos da sua stack atual.

    O sintoma aparece longe da causa: um runbook gerado começa a sugerir
    `argocd app rollback` para um time que roda Flux, onde o comando não existe.
    A tool ensinou o vocabulário errado.

=== "Certo"

    ```text
    rollback           → detecta o stack e despacha internamente
    deploy_status      → ArgoCD ou Flux, mesmo formato de resposta
    what_changed       → eventos + deploys + pipelines
    ```

    O chamador pergunta "como reverto isso?". Quem sabe a resposta é o servidor.

Agrupar por **role** tem o mesmo defeito, mais sutil. "Tool de SRE" e "tool de Developer" sugerem partição, mas `what_changed` serve aos quatro papéis igualmente. Role é lente de cobertura — útil para checar se você atendeu cada público — não critério de divisão.

---

## Granularidade

O erro mais comum é expor primitivas em vez de respostas.

| Granularidade | Exemplo | Problema |
|---|---|---|
| Baixa demais | `kubectl_get`, `kubectl_describe`, `kubectl_logs` | O modelo precisa orquestrar 4 chamadas e correlacionar — gasta contexto e erra a ordem |
| Alta demais | `fix_everything` | Opaco, intestável, e o modelo não sabe quando usar |
| Certa | `debug_pod_crash` | Uma pergunta, uma chamada, retorno já correlacionado |

A régua prática: **uma tool deve responder uma pergunta que um operador faria em voz alta.** "Por que esse pod está reiniciando?" é uma tool. "Me dá o describe" é um passo dentro dela.

---

## Adapters: um ponto de saída por protocolo

```text
adapters/
├── http.py                   # fetch_json — único lugar que faz HTTP
├── shell.py                  # kubectl via subprocess, com deadline
├── gitops/
│   ├── argocd.py             # REST API
│   └── flux.py               # CRDs via kubectl
└── observability/
    ├── prometheus.py
    └── loki.py
```

Centralizar é o que torna possível aplicar timeout, retry e deadline de forma consistente. `httpx.get()` espalhado pelo código significa que cada chamada tem seu próprio comportamento de falha — e você só descobre quais em produção.

```python
# a tool não sabe se é ArgoCD ou Flux
async def rollback(app: str, namespace: str) -> dict:
    stack = await detect_gitops(namespace)
    if stack == "argocd":
        return await argocd.rollback(app)
    # em Flux o estado desejado vive em git: devolve os passos,
    # não escreve no cluster
    return await flux.rollback_instructions(app, namespace)
```

---

## O formato de retorno é contrato

Todo retorno de tool de diagnóstico deve carregar três campos:

```json
{
  "subject": "api-7d9f-xk2p",
  "complete": false,
  "blind_spots": ["loki: connection timeout"]
}
```

| Campo | Por quê |
|---|---|
| `subject` | Escopo do sinal — sem ele, [correlação erra](rca.md) |
| `complete` | Relatório magro não pode ser lido como sistema saudável |
| `blind_spots` | Diz **qual** fonte faltou, não só que faltou algo |

!!! tip "Escreva o retorno pensando em quem vai ler: o modelo"
    JSON aninhado em cinco níveis é caro em token e fácil de interpretar errado.
    Prefira estrutura rasa, chaves explícitas e valores já interpretados —
    `"restarts": 47` vale mais que despejar o describe inteiro.

---

## Erro é retorno, não exceção

Uma tool que levanta exceção devolve stack trace ao cliente. Pior: o modelo costuma tratar isso como "não consegui" e tentar outra coisa, perdendo a informação de **por que** falhou.

```python
# ruim — o cliente recebe ruído
raise RuntimeError("403 Forbidden")

# bom — o modelo sabe o que fazer com isso
return {
    "complete": False,
    "unreadable": ["rbac: 403 Forbidden ao listar ClusterRoleBindings"],
    "summary": "AUDITORIA INCOMPLETA — sem permissão para ler bindings",
}
```

---

## Checklist de superfície

- [ ] Nome descreve a pergunta, sem fornecedor
- [ ] Docstring diz o que faz **e quando usar**
- [ ] Uma chamada responde uma pergunta completa
- [ ] Tipos e defaults declarados no schema
- [ ] Um ponto de saída por protocolo, com deadline
- [ ] Retorno raso, com `subject`, `complete` e `blind_spots`
- [ ] Falha vira campo estruturado, não exceção

---

## Próximos passos

- [Diagnóstico Assistido](rca.md) — correlação e grafo de causalidade
- [Segurança de Agentes](agent-security.md) — o que acontece quando a tool escreve
