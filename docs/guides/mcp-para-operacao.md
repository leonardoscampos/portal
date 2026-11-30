---
title: "Guia: MCP Aplicado a Operação"
description: "Decisões de arquitetura ao expor ferramental de DevOps a um agente via Model Context Protocol — superfície de tools, escopo de causalidade, retry e operações de escrita."
---

# MCP Aplicado a Operação

Dar a um LLM acesso ao seu cluster é fácil. Dar acesso **útil e seguro** é o problema real.

O Model Context Protocol (MCP) padroniza como um cliente — Claude, um IDE, um bot de Slack — descobre e chama ferramentas externas. A especificação resolve o transporte e o contrato. Ela não diz nada sobre a parte difícil: **quais** tools expor, com que granularidade, e o que fazer quando a fonte de dados não responde.

Este guia reúne as decisões de arquitetura que importam, extraídas da construção de um servidor MCP de troubleshooting para Developer, DevOps, DevSecOps e SRE.

---

## 1. Primeiro, desfaça a confusão sobre "agent"

O termo carrega bagagem. Num servidor MCP, um agent normalmente **não** é:

- um processo separado
- um pod sob demanda
- um LLM com loop próprio de raciocínio

Na prática, é um **módulo que registra tools** — agrupamento de código, nada mais. Chamar uma tool executa uma função no mesmo processo.

!!! warning "Por que isso importa"
    Se você modelar cada agent como um processo, vai pagar orquestração, descoberta e rede para resolver um problema de organização de arquivos. O loop de raciocínio já existe: é o cliente MCP. Seu servidor fornece capacidade, não cognição.

Agrupe agents por **coesão de domínio** — tudo que fala com GitOps num módulo, tudo que analisa repositório local em outro — porque isso reflete quais dependências cada grupo carrega.

---

## 2. Organize a superfície por pergunta, não por tecnologia

Esta é a decisão que mais se paga, e a mais fácil de errar.

A tentação é nomear tools pelo que elas chamam:

```text
rollback_argocd_app
rollback_flux_kustomization
get_argocd_sync_status
```

=== "O problema"

    O nome vaza o fornecedor para **todo** chamador. Inclui o LLM, que passa a
    raciocinar em termos da sua stack atual.

    O sintoma aparece longe da causa: um runbook gerado automaticamente começa a
    sugerir `argocd app rollback` para um time que usa Flux — onde esse comando
    não existe. A tool ensinou o vocabulário errado ao modelo.

=== "A correção"

    Uma tool por **pergunta**, que detecta o stack e despacha internamente:

    ```text
    rollback          → ArgoCD: chama a API
                      → Flux:   devolve os passos de git revert
    deploy_status     → ArgoCD ou Flux, mesmo formato de resposta
    what_changed      → eventos do cluster + deploys + pipelines
    ```

    O chamador pergunta "como reverto isso?". Quem sabe a resposta é o servidor.

Organizar por **role** tem o mesmo defeito, de forma mais sutil. "Tool de SRE" e "tool de Developer" sugerem partição, mas `what_changed` serve aos quatro papéis igualmente. Role é lente de cobertura — útil para verificar se você cobriu as perguntas de cada público — não critério de divisão.

---

## 3. Causalidade tem escopo, e o escopo é o pod

Quando a tool faz análise de causa raiz, ela precisa decidir quais sinais explicam quais. É aqui que relatórios automáticos ficam perigosos: um grafo de causalidade errado é mais nocivo que nenhum, porque parece raciocínio.

A regra que funciona: **cada sinal declara sobre o que ele é.**

```json
{ "signal": "ImagePullBackOff", "subject": "api-7d9f-xk2p" }
{ "signal": "OOMKilled",        "subject": "api-6c8a-m4rt" }
{ "signal": "p99_latency_high", "subject": null }
```

Um `subject` nulo significa que o sinal é do serviço ou do namespace inteiro — um percentil de latência, uma falha de sync, uma razão de saturação.

!!! danger "Dois pods diferentes nunca explicam um ao outro"
    Num rolling deploy, o pod novo não baixa a imagem e o pod velho morre de um
    OOM próprio. São **duas falhas independentes**.

    Um grafo ingênuo liga as duas e reporta o crash do velho como consequência do
    registry. Quem for corrigir a tag da imagem resolve metade e encontra o
    segundo pod ainda quebrado — agora sem relatório que o explique.

Sinais sem `subject` continuam ligáveis nas duas direções, porque aí o vínculo é real: pressão de memória no namespace explica um pod específico levar OOMKill, e um pod em crash explica a taxa de erro do serviço. Dentro de um mesmo pod a cadeia segue colapsando — liveness probe falhando explica o CrashLoop daquele pod.

---

## 4. Falha transitória e ponto cego são coisas diferentes

Toda chamada HTTP externa falha eventualmente. A questão é distinguir o que vale repetir do que precisa ser **reportado como desconhecido**.

### O que repetir

| Situação | Repete? | Por quê |
|---|---|---|
| Erro de transporte, `429`, `502`, `503`, `504` | ✅ até 3× | Transitório por natureza |
| `4xx` | ❌ | Erro de quem chamou — repetir não conserta |
| `500` | ❌ | Normalmente a própria query |
| Qualquer mutação | ❌ | Ver abaixo |

Backoff curto com jitter (0,25s e 0,75s) cobre o caso comum sem virar espera.

### A regra que protege a latência

> Só repita enquanto o tempo decorrido ainda for **menor que o timeout**.

As fontes são consultadas em paralelo e o relatório só fica pronto quando a mais lenta responde. Repetir uma chamada que **já estourou o timeout** triplicaria o diagnóstico inteiro.

Uma conexão recusada falha em milissegundos — repetir não custa nada. Um timeout nunca é repetido. Com essa regra, um diagnóstico com todas as fontes inacessíveis leva o mesmo tempo que levava antes de o retry existir.

### Mutação nunca repete

Um `503` num `sync` é ambíguo: pode ter sido aceito e a resposta se perdido. Repetir aplicaria o deploy duas vezes.

### O que não se recupera vira ponto cego

```json
{
  "complete": false,
  "blind_spots": ["loki: connection timeout", "datadog: 403 Forbidden"],
  "summary": "DIAGNÓSTICO INCOMPLETO — 2 fontes não responderam"
}
```

!!! tip "Relatório magro não é serviço saudável"
    Sem essa distinção, uma fonte fora do ar vira silêncio, e silêncio é lido
    como "nada de errado". O campo `complete` existe para impedir exatamente essa
    leitura.

---

## 5. Em segurança, "nada encontrado" falso é pior que erro

A regra acima pesa mais em tools de auditoria. Uma varredura de RBAC que não conseguiu ler o cluster **não pode** reportar ausência de achados.

A tool precisa separar três estados:

| Estado | Exemplo | Como reportar |
|---|---|---|
| Respondeu, vazio | CRD não instalado, objeto `NotFound` | Vazio legítimo, em silêncio |
| Não conseguiu perguntar | `Forbidden`, token expirado, API server fora | `unreadable` + `complete: false` |
| Respondeu parcialmente | Gatekeeper visível, constraints ilegíveis | Também incompleto |

O último caso é o que escapa com mais frequência. "Gatekeeper está instalado e não há violations" é uma afirmação muito diferente de "Gatekeeper está instalado e eu não consegui ler as constraints".

Quando há qualquer `unreadable`, o resumo deve abrir com **AUDITORIA INCOMPLETA** em vez de afirmar conformidade.

---

## 6. Escrita é outra classe de risco

Um servidor que lê o cluster e um que pode dar rollback em produção não são o mesmo sistema, e não devem ter o mesmo padrão de configuração.

```bash
# Desligado por padrão — sem isso, sync e rollback recusam
# antes mesmo de chegar na API
MCP_ALLOW_MUTATIONS=true
```

Três camadas, não uma:

1. **Flag explícita** — a capacidade de escrita não existe sem ela
2. **RBAC separado** — o binding padrão é read-only; escrita exige vincular uma ServiceAccount à parte
3. **Token forte obrigatório** — o servidor recusa subir sem um bearer token de tamanho mínimo

!!! note "Onde o estado desejado vive em git, não escreva no cluster"
    Em Flux, `rollback` não chama API nenhuma: a fonte da verdade é o repositório.
    A tool devolve os comandos de `git revert` e a revisão atual.

    Escrever direto no cluster funcionaria por alguns segundos, até o
    reconciliador desfazer — deixando o operador confuso e o git mentindo.

---

## 7. Checklist de projeto

Antes de expor um servidor MCP a um agente com acesso ao seu ambiente:

- [ ] Tools nomeadas por pergunta, sem nome de fornecedor na superfície
- [ ] Cada sinal de diagnóstico declara seu escopo (`subject`)
- [ ] Retry só em erro transitório, e só dentro do orçamento de tempo
- [ ] Mutação nunca repete
- [ ] Fonte inacessível vira ponto cego explícito, nunca silêncio
- [ ] Tools de segurança distinguem "vazio" de "não consegui ler"
- [ ] Escrita desligada por padrão, com RBAC próprio
- [ ] Autenticação obrigatória, sem modo de desenvolvimento aberto

---

## Próximos passos

O [tutorial de servidor MCP](../tutorials/mcp-troubleshooting-server.md) percorre a implantação prática: variáveis de ambiente, execução local, container e conexão do cliente.
