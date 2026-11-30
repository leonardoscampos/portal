---
title: AIOps & Correlation
description: Alert noise reduction, grouping by probable cause, and where deterministic rules still beat models.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations / aiops</span>
    <h1 class="dph-title">AIOps &amp; Correlation</h1>
    <p class="dph-desc">AIOps became a product label before it became a practice. The real problem is old and concrete: too many alerts, too little context, and an on-call who learned to mute the channel. Much of it is solved by disciplined configuration — and only what remains justifies a model.</p>
    <div class="dph-badges">
      <span class="tech-badge">Alertmanager</span>
      <span class="tech-badge">Prometheus</span>
      <span class="tech-badge">Zabbix</span>
      <span class="tech-badge">SLO</span>
    </div>
  </div>
</div>

[← Assisted Diagnosis](rca.md) | [Agent Security →](agent-security.md)

---

## First, the honest diagnosis

Most alert noise is not an intelligence problem. It is a configuration problem.

| Symptom | Real cause | Fix |
|---|---|---|
| 200 alerts in one incident | Alerting on symptoms, not services | Aggregate on `alert` + `service` |
| Alert that fires and clears itself | Missing `for:` | `for: 5m` kills transients |
| Same alert from 40 pods | Grouping by instance | `group_by` without `instance` |
| Alert nobody acts on | Should not be an alert | Make it a dashboard or report |

!!! tip "Do this before looking at AI"
    A well-grouped Alertmanager cuts more noise than any correlation model laid
    on top of a badly configured one. A model over noise produces noise
    correlation.

```yaml
route:
  group_by: ['alertname', 'service']    # never 'instance'
  group_wait: 30s                        # let the burst form
  group_interval: 5m
  repeat_interval: 4h
```

---

## Alert on symptoms, diagnose on causes

The classic SRE rule, still valid with an agent in the loop.

```yaml
# ✅ alert: the user is feeling it
- alert: CheckoutErrorBudgetBurn
  expr: |
    sum(rate(http_requests_total{service="checkout",code=~"5.."}[5m]))
      / sum(rate(http_requests_total{service="checkout"}[5m])) > 0.02
  for: 10m
  labels: { severity: page }

# ❌ do not alert: it is a possible cause, not impact
- alert: PodRestarted
```

`PodRestarted` does not disappear — it becomes a **diagnostic signal**, consumed by the [RCA engine](rca.md) when the symptom alert fires. Separating the two is what keeps the on-call from getting 40 pages for one incident.

---

## Grouping by probable cause

With symptom alerts reduced, the useful question remains: of these 6 simultaneous alerts, how many incidents are there?

The three dimensions that group best, in order of reliability:

| Dimension | Signal | Reliability |
|---|---|---|
| **Topology** | Same node, same AZ, same dependency | High — the relationship is structural |
| **Temporal** | Starting within the same short window | Medium — coincidence is common |
| **Textual** | Same message or label | High when it matches, low coverage |

!!! warning "Temporal proximity alone is the classic source of false grouping"
    In a busy cluster, two independent incidents starting in the same minute is
    routine, not exception. Use time as a **filter**, never as primary evidence —
    the exact same reason [two different pods do not explain each other](rca.md).

---

## Where rules still beat models

Not every operations problem improves with learned statistics.

| Problem | Better tool | Why |
|---|---|---|
| Disk will fill up | Simple linear regression | `predict_linear()` solves it and is auditable |
| Service is down | Threshold | Binary, needs no model |
| Weekly seasonality | Classical decomposition | Known pattern, a model is overkill |
| Multivariate anomaly | Learned detection | Here the space really is too large for a rule |
| Grouping incidents | Topology graph | The relationship is structural, not statistical |

```promql
# disk forecasting with no AI at all
predict_linear(node_filesystem_avail_bytes[6h], 4 * 3600) < 0
```

The question that separates the cases: **can you write the rule?** If you can, write it — a rule is deterministic, cheap, explainable and needs no retraining.

---

## Where the agent actually helps

The gain is not in deciding whether it is an incident. It is in **shortening the time between the question and the evidence**.

```text
without an agent                    with an agent
──────────────────────────          ──────────────────────────
alert fires                         alert fires
open Grafana                        tool gathers: firing alerts,
open Loki                             events, recent deploys,
open ArgoCD                           previous crash logs
run kubectl describe                ↓
correlate in your head              report with cited evidence
↓                                   ↓
hypothesis                          operator validates or discards
```

The operator still decides. What changed is that they start the decision with the evidence assembled instead of with five tabs open.

!!! note "The real gain is in context MTTD, not MTTR"
    The agent fixes nothing. It shortens the gathering phase, usually the largest
    slice of time in an incident that is not obvious.

---

## Metrics to judge whether it worked

Measuring AIOps by "alerts reduced" rewards silencing something important. Measure what matters:

| Metric | What it reveals |
|---|---|
| Actionable alerts / total | Quality, not volume |
| Time to first evidence | Where the agent actually helps |
| Incidents with no matching alert | Coverage — the metric nobody watches |
| False groupings per week | Whether correlation is inventing relationships |

The third is the most important and most forgotten. Reducing noise by silencing the right alert is a regression dressed as an improvement.

---

## Next steps

- [Agent Security](agent-security.md) — granting access without opening the cluster
- [Runbooks &amp; Response](runbooks.md) — from evidence to action
