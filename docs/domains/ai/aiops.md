---
title: AIOps & Correlação
description: Redução de ruído de alerta, agrupamento por causa provável e onde regra determinística ainda vence modelo.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ia-operacao-assistida / aiops</span>
    <h1 class="dph-title">AIOps &amp; Correlação</h1>
    <p class="dph-desc">AIOps virou rótulo de produto antes de virar prática. O problema real é antigo e concreto: alerta demais, contexto de menos, e um plantonista que aprendeu a silenciar o canal. Boa parte disso se resolve com configuração disciplinada — e só o que sobra justifica modelo.</p>
    <div class="dph-badges">
      <span class="tech-badge">Alertmanager</span>
      <span class="tech-badge">Prometheus</span>
      <span class="tech-badge">Zabbix</span>
      <span class="tech-badge">SLO</span>
    </div>
  </div>
</div>

[← Diagnóstico Assistido](rca.md) | [Segurança de Agentes →](agent-security.md)

---

## Primeiro, o diagnóstico honesto

A maior parte do ruído de alerta não é problema de inteligência. É problema de configuração.

| Sintoma | Causa real | Solução |
|---|---|---|
| 200 alertas num incidente | Alerta por sintoma, não por serviço | Agregar em `alert` + `service` |
| Alerta que dispara e some sozinho | Falta de `for:` | `for: 5m` elimina transiente |
| Mesmo alerta de 40 pods | Agrupamento por instância | `group_by` sem `instance` |
| Alerta que ninguém age | Não deveria ser alerta | Vira dashboard ou relatório |

!!! tip "Faça isso antes de olhar para IA"
    Um Alertmanager bem agrupado corta mais ruído que qualquer modelo de
    correlação aplicado em cima de um mal configurado. Modelo sobre ruído produz
    correlação de ruído.

```yaml
route:
  group_by: ['alertname', 'service']    # nunca 'instance'
  group_wait: 30s                        # deixa o burst se formar
  group_interval: 5m
  repeat_interval: 4h
```

---

## Alerte sobre sintoma, diagnostique sobre causa

A regra clássica de SRE, e continua valendo com agente no circuito.

```yaml
# ✅ alerta: o usuário está sentindo
- alert: CheckoutErrorBudgetBurn
  expr: |
    sum(rate(http_requests_total{service="checkout",code=~"5.."}[5m]))
      / sum(rate(http_requests_total{service="checkout"}[5m])) > 0.02
  for: 10m
  labels: { severity: page }

# ❌ não alerte: é causa possível, não impacto
- alert: PodRestarted
```

O `PodRestarted` não some — ele vira **sinal de diagnóstico**, consumido pelo [motor de RCA](rca.md) quando o alerta de sintoma dispara. Separar os dois é o que impede o plantonista de receber 40 páginas para um incidente.

---

## Agrupamento por causa provável

Com os alertas de sintoma reduzidos, sobra a pergunta útil: destes 6 alertas simultâneos, quantos incidentes são?

As três dimensões que mais agrupam, em ordem de confiabilidade:

| Dimensão | Sinal | Confiabilidade |
|---|---|---|
| **Topologia** | Mesmo nó, mesma AZ, mesma dependência | Alta — relação é estrutural |
| **Temporal** | Início dentro da mesma janela curta | Média — coincidência é comum |
| **Textual** | Mesma mensagem ou label | Alta quando bate, baixa cobertura |

!!! warning "Proximidade temporal sozinha é a fonte clássica de falso agrupamento"
    Num cluster movimentado, dois incidentes independentes começando no mesmo
    minuto é rotina, não exceção. Use tempo como **filtro**, nunca como
    evidência principal — exatamente o mesmo motivo pelo qual
    [dois pods diferentes não se explicam](rca.md).

---

## Onde regra ainda ganha de modelo

Nem todo problema de operação melhora com estatística aprendida.

| Problema | Melhor ferramenta | Por quê |
|---|---|---|
| Disco vai encher | Regressão linear simples | `predict_linear()` resolve e é auditável |
| Serviço caiu | Limiar | Binário, não precisa de modelo |
| Sazonalidade semanal | Decomposição clássica | Padrão conhecido, modelo é overkill |
| Anomalia multivariada | Detecção aprendida | Aí sim o espaço é grande demais para regra |
| Agrupar incidente | Grafo de topologia | Relação é estrutural, não estatística |

```promql
# previsão de disco sem nenhuma IA
predict_linear(node_filesystem_avail_bytes[6h], 4 * 3600) < 0
```

A pergunta que separa os casos: **você consegue escrever a regra?** Se consegue, escreva — regra é determinística, barata, explicável e não precisa de retreino.

---

## Onde o agente de fato ajuda

O ganho não está em decidir se é incidente. Está em **reduzir o tempo entre a pergunta e a evidência**.

```text
sem agente                          com agente
──────────────────────────          ──────────────────────────
alerta dispara                      alerta dispara
abre Grafana                        tool reúne: alertas firing,
abre Loki                             eventos, deploys recentes,
abre ArgoCD                           logs do crash anterior
roda kubectl describe               ↓
correlaciona na cabeça              relatório com evidência citada
↓                                   ↓
hipótese                            operador valida ou descarta
```

O operador continua decidindo. O que mudou é que ele começa a decisão com a evidência reunida em vez de com cinco abas abertas.

!!! note "O ganho real é em MTTD de contexto, não em MTTR"
    O agente não conserta nada. Ele encurta a fase de levantamento, que costuma
    ser a maior fatia do tempo num incidente que não é óbvio.

---

## Métricas para avaliar se funcionou

Medir AIOps por "alertas reduzidos" premia silenciar coisa importante. Meça o que importa:

| Métrica | O que revela |
|---|---|
| Alertas acionáveis / total | Qualidade, não volume |
| Tempo até primeira evidência | Onde o agente de fato ajuda |
| Incidentes sem alerta correspondente | Cobertura — a métrica que ninguém olha |
| Falsos agrupamentos por semana | Se a correlação está inventando relação |

A terceira é a mais importante e a mais esquecida. Reduzir ruído silenciando o alerta certo é piora disfarçada de melhora.

---

## Próximos passos

- [Segurança de Agentes](agent-security.md) — dando acesso sem abrir o cluster
- [Runbooks &amp; Resposta](runbooks.md) — da evidência à ação
