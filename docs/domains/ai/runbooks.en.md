---
title: Runbooks & Response
description: A generated runbook with mitigation, verification and rollback plan — citing the evidence it used, and proposing instead of executing.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations / runbooks</span>
    <h1 class="dph-title">Runbooks &amp; Response</h1>
    <p class="dph-desc">A diagnosis without a next step is a report. A generated runbook closes the gap between knowing the cause and acting on it — provided it states the evidence it rests on and admits when it has no basis to assert.</p>
    <div class="dph-badges">
      <span class="tech-badge">Runbooks</span>
      <span class="tech-badge">Post-mortem</span>
      <span class="tech-badge">SRE</span>
      <span class="tech-badge">Error budget</span>
    </div>
  </div>
</div>

[← Agent Security](agent-security.md) | [AI Overview →](index.md)

---

## The four parts

A useful runbook has a fixed structure. Free-form model text becomes a pretty paragraph nobody can execute under pressure.

| Part | Question it answers | Format |
|---|---|---|
| **Mitigation** | What do I do now to stop the bleeding? | Commands, in order |
| **Verification** | How do I know it worked? | Query or metric, with expected value |
| **Rollback** | What if it gets worse? | Commands to undo |
| **Post-mortem** | What do I record? | Timeline + evidence |

---

## Mitigation cites the evidence

The difference between a trustworthy runbook and a formatted guess is the citation.

=== "Without citation"

    ```text
    Mitigation:
      1. Increase the deployment memory limit
      2. Restart the pods
    ```

    It may be right. The operator has no way to know without redoing the whole
    investigation — which is exactly the time the runbook was meant to save.

=== "With citation"

    ```text
    Mitigation — root cause: insufficient memory limit
      evidence: OOMKilled 3× in 10min on pod api-6c8a-m4rt
                memory.working_set p95 = 498Mi against a 512Mi limit
                no image change in the last 72h

      1. kubectl -n production set resources deploy/api \
           --limits=memory=1Gi
      2. kubectl -n production rollout status deploy/api --timeout=3m
    ```

    Now the operator validates the reasoning in ten seconds — and disagrees when
    it is wrong, which is the part that matters.

!!! warning "Without a confirmed root cause, do not generate mitigation"
    If the diagnosis came back with `complete: false` or `root_cause: null`, the
    runbook must list **hypotheses with what is left to check**, never commands.
    Mitigation on partial evidence is how an agent causes an incident instead of
    resolving one.

---

## Verification must be measurable

```text
Verification (wait 5min after mitigation):
  ✓ No new OOMKill
      kubectl -n production get events --field-selector reason=OOMKilling
      expected: no event after <timestamp>

  ✓ Error rate below threshold
      sum(rate(http_requests_total{service="api",code=~"5.."}[5m]))
        / sum(rate(http_requests_total{service="api"}[5m]))
      expected: < 0.02
```

"Check that the service is back to normal" is not verification. A command plus an expected value is.

---

## Propose, do not execute

The action stays one human step away. It is the same layer that caps the damage from a [content injection](agent-security.md).

```text
┌─ proposed action ────────────────────────────────┐
│  rollback  app=checkout  revision 47 → 46        │
│                                                  │
│  reason: error rate rose from 0.1% to 12%        │
│          3min after the revision 47 sync         │
│  impact: 4 pods restart, ~30s of degradation     │
│                                                  │
│  [ approve ]   [ reject ]                        │
└──────────────────────────────────────────────────┘
```

Three mandatory fields: **what**, **why** and **what the impact is**. Approval without a declared impact is blind approval.

---

## What to automate without a human

Not every response needs approval. The yardstick is **reversibility**.

| Action | Automate? | Why |
|---|---|---|
| Collect diagnosis | ✅ | Read only |
| Open an incident and notify | ✅ | Reversible, low cost |
| Scale replicas within a defined ceiling | ⚠️ with a cap | Reversible, but costs money |
| Restart a pod | ⚠️ depends | May destroy crash evidence |
| Roll back a deploy | ❌ | Reversible, but changes what is in production |
| Touch data or migrations | ❌ | Irreversible |

!!! note "Restarting a pod is more destructive than it looks"
    A restart erases the previous container's logs when there is no aggregation.
    In diagnosis, that is destroying the evidence before reading it. Make sure
    Loki or an equivalent exists before automating any restart.

---

## The post-mortem starts during the incident

The timeline is expensive to reconstruct later and cheap to capture live. The agent already gathered the data — record it.

```markdown
## Timeline
14:02  revision 47 synced (ArgoCD, by: pipeline #1842)
14:05  CheckoutErrorBudgetBurn alert fires
14:07  diagnosis: root cause = revision 47, evidence = 3 sources
14:09  rollback to 46 approved by <operator>
14:11  error rate back to 0.1%

## Blind spots during the incident
- Loki unavailable between 14:05 and 14:12 (no application logs)

## Error budget
consumed: 4.2% of the month
```

The **blind spots** section is the most neglected and the one that generates the most improvement work: it shows where observability failed exactly when it was needed.

---

## Anti-patterns

| Anti-pattern | Why it hurts |
|---|---|
| Runbook with no cited evidence | The operator redoes the investigation — the gain is lost |
| Mitigation on an unconfirmed cause | The agent becomes the cause of the second incident |
| "Check that it normalized" | Not verifiable, not verification |
| Automatic rollback execution | Trades speed for risk that rarely pays |
| A runbook that ignores the contributing factor | Fixes today, repeats next week |

---

## Next steps

- [Assisted Diagnosis](rca.md) — where the root cause comes from
- [Tutorial: MCP Server](../../tutorials/mcp-troubleshooting-server.md) — practical implementation
