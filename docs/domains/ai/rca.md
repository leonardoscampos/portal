---
title: Diagnóstico Assistido
description: Grafo de causalidade com escopo por pod, separação entre causa raiz e fator contribuinte, e ponto cego explícito em vez de silêncio.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ia-operacao-assistida / rca</span>
    <h1 class="dph-title">Diagnóstico Assistido</h1>
    <p class="dph-desc">Correlacionar sinais é o que transforma um despejo de dados em diagnóstico. Também é onde relatório automático fica perigoso: um grafo de causalidade errado é pior que nenhum, porque se parece com raciocínio e o operador confia.</p>
    <div class="dph-badges">
      <span class="tech-badge">RCA</span>
      <span class="tech-badge">Causalidade</span>
      <span class="tech-badge">Blind spots</span>
      <span class="tech-badge">Correlação</span>
    </div>
  </div>
</div>

[← Agents &amp; Tools](agents.md) | [AIOps &amp; Correlação →](aiops.md)

---

## O problema: correlação não é causalidade

Dois sinais acontecendo juntos num cluster têm muitas explicações. Deploy e pico de erro podem ser causa e efeito, ou ambos efeito de uma terceira coisa, ou coincidência num cluster movimentado.

Um motor de RCA precisa de uma regra de ligação **conservadora**. É melhor reportar dois incidentes separados do que inventar uma relação.

---

## Todo sinal declara seu escopo

A regra que sustenta o resto: cada sinal diz **sobre o que** ele é.

```json
{ "signal": "ImagePullBackOff", "subject": "api-7d9f-xk2p" }
{ "signal": "OOMKilled",        "subject": "api-6c8a-m4rt" }
{ "signal": "p99_latency_high", "subject": null }
{ "signal": "sync_failed",      "subject": null }
```

Um `subject` nulo significa que o sinal pertence ao serviço ou ao namespace inteiro — um percentil, uma falha de sync, uma razão de saturação. Um `subject` preenchido significa que o sinal é **daquele pod**.

---

## Dois pods diferentes nunca explicam um ao outro

!!! danger "O caso que motiva a regra"
    Rolling deploy em andamento. O pod **novo** não consegue baixar a imagem
    (`ImagePullBackOff`). O pod **velho** está morrendo de um OOM próprio,
    causado por um vazamento que já existia.

    São **duas falhas independentes** que coincidiram no tempo.

Um grafo ingênuo liga as duas por proximidade temporal e reporta:

```text
CAUSA RAIZ:  ImagePullBackOff — registry inacessível
  └── consequência: pod api-6c8a-m4rt em CrashLoop
```

Quem lê corrige a tag da imagem, o deploy completa — e encontra o segundo pod ainda quebrado, agora sem nenhum relatório que o explique. O diagnóstico não só errou: ele **escondeu** a segunda falha.

Com escopo, o relatório diz duas:

```text
INCIDENTE 1 — api-7d9f-xk2p
  ImagePullBackOff — registry inacessível

INCIDENTE 2 — api-6c8a-m4rt
  OOMKilled (3× em 10min) — limite de memória 512Mi
```

---

## Quando a ligação é legítima

Sinais **sem** `subject` continuam ligáveis nas duas direções, porque aí o vínculo é real:

| De | Para | Por quê |
|---|---|---|
| Pressão de memória no namespace | OOMKill num pod específico | O escopo maior explica o menor |
| Pod em CrashLoop | Taxa de erro do serviço | O escopo menor alimenta o maior |
| Liveness probe falhando | CrashLoop **do mesmo pod** | Mesmo subject, cadeia colapsa |
| OOM no pod A | CrashLoop no pod B | ❌ Dois subjects diferentes |

```python
def pode_ligar(a: Signal, b: Signal) -> bool:
    if a.subject and b.subject:
        return a.subject == b.subject      # mesma entidade apenas
    return True                            # escopo amplo liga nos dois sentidos
```

---

## Causa raiz e fator contribuinte

Nem todo nó do grafo tem o mesmo peso. Separar os dois evita que o operador persiga sintoma.

| Classe | Definição | Exemplo |
|---|---|---|
| **Causa raiz** | Remover isso faz o incidente parar | Registry inacessível |
| **Fator contribuinte** | Piora ou acelera, mas não origina | `maxUnavailable: 50%` acelerou a queda |
| **Sintoma** | Efeito observável, nunca acionável | Taxa de erro em 40% |

O runbook gerado deve agir sobre a causa raiz e **mencionar** os contribuintes — porque é neles que mora a prevenção da próxima vez.

---

## Ponto cego é obrigatório

As fontes são consultadas em paralelo, e algumas falham. O que não se recupera tem que virar **ponto cego explícito**, nunca silêncio.

```json
{
  "complete": false,
  "blind_spots": [
    "loki: connection timeout após 10s",
    "datadog: 403 Forbidden"
  ],
  "root_cause": null,
  "summary": "DIAGNÓSTICO INCOMPLETO — 2 de 5 fontes não responderam"
}
```

!!! warning "Relatório magro não é sistema saudável"
    Sem esse contrato, Loki fora do ar vira "nenhum log relevante encontrado", e
    quem lê conclui que a aplicação está quieta. O campo `complete` existe
    exatamente para impedir essa leitura.

E quando há ponto cego, `root_cause` deve ser `null` em vez de apontar a melhor hipótese disponível. Causa raiz afirmada sobre evidência parcial é o pior produto possível de um motor de RCA.

---

## Limiares: configuração, não constante

O que conta como sinal depende do serviço. Um batch noturno com p99 de 4s está saudável; uma API de checkout com p99 de 1,2s está em incidente.

```bash
THRESHOLD_ERROR_RATE=0.05          # 5% de erro gera sinal
THRESHOLD_LATENCY_P99_S=1.0        # p99 acima de 1s gera sinal
THRESHOLD_CPU_THROTTLE=0.25        # 25% dos períodos com throttling
THRESHOLD_MEMORY_PRESSURE=0.90     # 90% do limite
```

Limiar cravado no código vira falso positivo em metade da frota — e falso positivo treina o time a ignorar o relatório.

---

## Próximos passos

- [AIOps &amp; Correlação](aiops.md) — ruído de alerta e agrupamento
- [Runbooks &amp; Resposta](runbooks.md) — o que fazer com o diagnóstico
