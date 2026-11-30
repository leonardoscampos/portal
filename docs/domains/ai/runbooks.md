---
title: Runbooks & Resposta
description: Runbook gerado com mitigação, verificação e plano de rollback — citando a evidência que usou, e propondo em vez de executar.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ia-operacao-assistida / runbooks</span>
    <h1 class="dph-title">Runbooks &amp; Resposta</h1>
    <p class="dph-desc">Um diagnóstico sem próximo passo é um relatório. Runbook gerado fecha a distância entre saber a causa e agir sobre ela — desde que diga em que evidência se apoia e admita quando não tem base para afirmar.</p>
    <div class="dph-badges">
      <span class="tech-badge">Runbooks</span>
      <span class="tech-badge">Post-mortem</span>
      <span class="tech-badge">SRE</span>
      <span class="tech-badge">Error budget</span>
    </div>
  </div>
</div>

[← Segurança de Agentes](agent-security.md) | [Visão Geral de IA →](index.md)

---

## As quatro partes

Um runbook útil tem estrutura fixa. Texto livre gerado por modelo vira parágrafo bonito que ninguém consegue executar sob pressão.

| Parte | Pergunta que responde | Formato |
|---|---|---|
| **Mitigação** | O que faço agora para parar o sangramento? | Comandos, em ordem |
| **Verificação** | Como sei que funcionou? | Consulta ou métrica, com valor esperado |
| **Rollback** | E se piorar? | Comandos para desfazer |
| **Post-mortem** | O que registro? | Linha do tempo + evidência |

---

## Mitigação cita a evidência

A diferença entre runbook confiável e palpite formatado é a citação.

=== "Sem citação"

    ```text
    Mitigação:
      1. Aumentar o limite de memória do deployment
      2. Reiniciar os pods
    ```

    Pode estar certo. O operador não tem como saber sem refazer a investigação
    inteira — que é exatamente o tempo que o runbook deveria ter poupado.

=== "Com citação"

    ```text
    Mitigação — causa raiz: limite de memória insuficiente
      evidência: OOMKilled 3× em 10min no pod api-6c8a-m4rt
                 memory.working_set p95 = 498Mi contra limite de 512Mi
                 sem mudança de imagem nas últimas 72h

      1. kubectl -n producao set resources deploy/api \
           --limits=memory=1Gi
      2. kubectl -n producao rollout status deploy/api --timeout=3m
    ```

    Agora o operador valida o raciocínio em dez segundos — e discorda quando
    estiver errado, que é a parte que importa.

!!! warning "Sem causa raiz confirmada, não gere mitigação"
    Se o diagnóstico veio com `complete: false` ou `root_cause: null`, o runbook
    deve listar **hipóteses com o que falta checar**, nunca comandos. Mitigação
    sobre evidência parcial é como um agente causa incidente em vez de resolver.

---

## Verificação precisa ser mensurável

```text
Verificação (aguarde 5min após a mitigação):
  ✓ Nenhum OOMKill novo
      kubectl -n producao get events --field-selector reason=OOMKilling
      esperado: nenhum evento posterior a <timestamp>

  ✓ Taxa de erro abaixo do limiar
      sum(rate(http_requests_total{service="api",code=~"5.."}[5m]))
        / sum(rate(http_requests_total{service="api"}[5m]))
      esperado: < 0.02
```

"Verifique se o serviço voltou ao normal" não é verificação. Comando mais valor esperado é.

---

## Propor, não executar

A ação fica a um passo humano de distância. É a mesma camada que limita o estrago de uma [injeção por conteúdo](agent-security.md).

```text
┌─ ação proposta ──────────────────────────────────┐
│  rollback  app=checkout  revisão 47 → 46         │
│                                                  │
│  motivo: taxa de erro subiu de 0,1% para 12%     │
│          3min após o sync da revisão 47          │
│  impacto: 4 pods reiniciam, ~30s de degradação   │
│                                                  │
│  [ aprovar ]   [ recusar ]                       │
└──────────────────────────────────────────────────┘
```

Três campos obrigatórios: **o que**, **por quê** e **qual o impacto**. Aprovação sem impacto declarado é aprovação às cegas.

---

## O que automatizar sem humano

Nem toda resposta precisa de aprovação. A régua é **reversibilidade**.

| Ação | Automatizar? | Por quê |
|---|---|---|
| Coletar diagnóstico | ✅ | Somente leitura |
| Abrir incidente e notificar | ✅ | Reversível, baixo custo |
| Escalar réplicas dentro de teto definido | ⚠️ com limite | Reversível, mas custa dinheiro |
| Reiniciar pod | ⚠️ depende | Pode destruir evidência do crash |
| Rollback de deploy | ❌ | Reversível, mas muda o que está em produção |
| Mexer em dado ou migração | ❌ | Irreversível |

!!! note "Reiniciar pod é mais destrutivo do que parece"
    Um restart apaga os logs do container anterior se não houver agregação. Em
    diagnóstico, isso é destruir a evidência antes de ler. Garanta Loki ou
    equivalente antes de automatizar qualquer restart.

---

## Post-mortem começa no incidente

A linha do tempo é cara de reconstruir depois e barata de capturar durante. O agente já reuniu os dados — registre.

```markdown
## Linha do tempo
14:02  sync da revisão 47 (ArgoCD, por: pipeline #1842)
14:05  alerta CheckoutErrorBudgetBurn dispara
14:07  diagnóstico: causa raiz = revisão 47, evidência = 3 fontes
14:09  rollback para 46 aprovado por <operador>
14:11  taxa de erro volta a 0,1%

## Pontos cegos durante o incidente
- Loki indisponível entre 14:05 e 14:12 (sem logs de aplicação)

## Error budget
consumido: 4,2% do mês
```

A seção de **pontos cegos** é a mais negligenciada e a que mais gera ação de melhoria: ela mostra onde a observabilidade falhou justo quando era necessária.

---

## Anti-padrões

| Anti-padrão | Por quê dói |
|---|---|
| Runbook sem citar evidência | Operador refaz a investigação — perde o ganho |
| Mitigação sobre causa não confirmada | Agente vira causa do segundo incidente |
| "Verifique se normalizou" | Não é verificável, não é verificação |
| Execução automática de rollback | Troca velocidade por risco que raramente compensa |
| Runbook que ignora o contribuinte | Resolve hoje, repete semana que vem |

---

## Próximos passos

- [Diagnóstico Assistido](rca.md) — de onde vem a causa raiz
- [Tutorial: Servidor MCP](../../tutorials/mcp-troubleshooting-server.md) — implementação prática
