---
title: Assisted Diagnosis
description: Causality graph scoped per pod, separating root cause from contributing factor, with explicit blind spots instead of silence.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations / rca</span>
    <h1 class="dph-title">Assisted Diagnosis</h1>
    <p class="dph-desc">Correlating signals is what turns a data dump into a diagnosis. It is also where automated reports get dangerous: a wrong causality graph is worse than none, because it looks like reasoning and the operator trusts it.</p>
    <div class="dph-badges">
      <span class="tech-badge">RCA</span>
      <span class="tech-badge">Causality</span>
      <span class="tech-badge">Blind spots</span>
      <span class="tech-badge">Correlation</span>
    </div>
  </div>
</div>

[← Agents &amp; Tools](agents.md) | [AIOps &amp; Correlation →](aiops.md)

---

## The problem: correlation is not causation

Two signals happening together in a cluster have many explanations. A deploy and an error spike may be cause and effect, or both effects of a third thing, or coincidence in a busy cluster.

An RCA engine needs a **conservative** linking rule. Reporting two separate incidents beats inventing a relationship.

---

## Every signal declares its scope

The rule that holds up the rest: each signal states **what it is about**.

```json
{ "signal": "ImagePullBackOff", "subject": "api-7d9f-xk2p" }
{ "signal": "OOMKilled",        "subject": "api-6c8a-m4rt" }
{ "signal": "p99_latency_high", "subject": null }
{ "signal": "sync_failed",      "subject": null }
```

A null `subject` means the signal belongs to the service or the whole namespace — a percentile, a sync failure, a saturation reason. A filled `subject` means the signal is **about that pod**.

---

## Two different pods never explain each other

!!! danger "The case that motivates the rule"
    A rolling deploy is under way. The **new** pod cannot pull its image
    (`ImagePullBackOff`). The **old** pod is dying of its own OOM, caused by a
    leak that was already there.

    These are **two independent failures** that coincided in time.

A naive graph links them by temporal proximity and reports:

```text
ROOT CAUSE:  ImagePullBackOff — registry unreachable
  └── consequence: pod api-6c8a-m4rt in CrashLoop
```

The reader fixes the image tag, the deploy completes — and finds the second pod still broken, now with no report explaining it. The diagnosis did not merely get it wrong: it **hid** the second failure.

With scope, the report says two:

```text
INCIDENT 1 — api-7d9f-xk2p
  ImagePullBackOff — registry unreachable

INCIDENT 2 — api-6c8a-m4rt
  OOMKilled (3× in 10min) — memory limit 512Mi
```

---

## When the link is legitimate

Signals **without** a `subject` remain linkable in both directions, because there the link is real:

| From | To | Why |
|---|---|---|
| Namespace memory pressure | OOMKill on a specific pod | The wider scope explains the narrower |
| Pod in CrashLoop | Service error rate | The narrower scope feeds the wider |
| Failing liveness probe | CrashLoop of **the same pod** | Same subject, chain collapses |
| OOM on pod A | CrashLoop on pod B | ❌ Two different subjects |

```python
def can_link(a: Signal, b: Signal) -> bool:
    if a.subject and b.subject:
        return a.subject == b.subject      # same entity only
    return True                            # broad scope links both ways
```

---

## Root cause and contributing factor

Not every node in the graph carries the same weight. Separating the two keeps the operator from chasing symptoms.

| Class | Definition | Example |
|---|---|---|
| **Root cause** | Removing it stops the incident | Registry unreachable |
| **Contributing factor** | Worsens or accelerates, does not originate | `maxUnavailable: 50%` sped up the fall |
| **Symptom** | Observable effect, never actionable | Error rate at 40% |

The generated runbook should act on the root cause and **mention** the contributors — because prevention for next time lives in them.

---

## Blind spots are mandatory

Sources are queried in parallel, and some fail. What does not recover must become an **explicit blind spot**, never silence.

```json
{
  "complete": false,
  "blind_spots": [
    "loki: connection timeout after 10s",
    "datadog: 403 Forbidden"
  ],
  "root_cause": null,
  "summary": "INCOMPLETE DIAGNOSIS — 2 of 5 sources did not respond"
}
```

!!! warning "A thin report is not a healthy system"
    Without this contract, Loki being down becomes "no relevant logs found", and
    the reader concludes the application is quiet. The `complete` field exists
    precisely to block that reading.

And when there is a blind spot, `root_cause` should be `null` rather than pointing at the best available hypothesis. A root cause asserted on partial evidence is the worst possible output of an RCA engine.

---

## Thresholds: configuration, not constants

What counts as a signal depends on the service. A nightly batch with a 4s p99 is healthy; a checkout API with a 1.2s p99 is in an incident.

```bash
THRESHOLD_ERROR_RATE=0.05          # 5% error rate raises a signal
THRESHOLD_LATENCY_P99_S=1.0        # p99 above 1s raises a signal
THRESHOLD_CPU_THROTTLE=0.25        # 25% of periods throttled
THRESHOLD_MEMORY_PRESSURE=0.90     # 90% of the limit
```

A threshold hardcoded becomes a false positive across half the fleet — and false positives train the team to ignore the report.

---

## Next steps

- [AIOps &amp; Correlation](aiops.md) — alert noise and grouping
- [Runbooks &amp; Response](runbooks.md) — what to do with the diagnosis
