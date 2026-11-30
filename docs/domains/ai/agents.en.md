---
title: Agents & Tool Design
description: How to design an MCP server surface — naming by question, granularity, adapters and grouping by cohesion.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations / agents</span>
    <h1 class="dph-title">Agents &amp; Tool Design</h1>
    <p class="dph-desc">The quality of an MCP server lives almost entirely in the surface it exposes. Name, granularity and return shape decide whether the model gets the call right — and a schema mistake surfaces as a model mistake, in the wrong place to debug.</p>
    <div class="dph-badges">
      <span class="tech-badge">Tool design</span>
      <span class="tech-badge">Adapters</span>
      <span class="tech-badge">Python</span>
      <span class="tech-badge">Cohesion</span>
    </div>
  </div>
</div>

[← Model Context Protocol](mcp.md) | [Assisted Diagnosis →](rca.md)

---

## What an "agent" is here

The term carries framework baggage. In an MCP server, an agent usually is **not** a separate process, nor an on-demand pod, nor an LLM with its own loop.

It is a **module that registers tools**. Code grouping. Calling a tool runs a function in the same process.

```text
ai/
├── server.py                 # registers everything, exposes SSE
└── agents/
    ├── troubleshoot.py       # diagnose_service, debug_pod_crash, search_logs
    ├── deploy.py             # deploy_status, diff_desired_vs_live, sync, rollback
    ├── sre.py                # what_changed, get_active_alerts, query_metrics
    └── security_scan.py      # scan_image, audit_rbac, check_admission_policies
```

!!! warning "Do not turn grouping into architecture"
    Modeling each agent as a process costs orchestration, discovery and network
    to solve a file-organization problem. The reasoning loop already exists: it
    is the client. Your server provides capability, not cognition.

The grouping criterion is **dependency cohesion**: everything that talks to GitOps in one module, everything that analyzes a local repository in another. That way one group does not drag in the other's dependencies.

---

## Name by the question, not the technology

This is the highest-impact decision on this page.

=== "Wrong"

    ```text
    rollback_argocd_app
    rollback_flux_kustomization
    get_argocd_sync_status
    ```

    The name leaks the vendor to **every** caller — including the model, which
    starts reasoning in terms of your current stack.

    The symptom shows up far from the cause: a generated runbook starts
    suggesting `argocd app rollback` to a team running Flux, where the command
    does not exist. The tool taught the wrong vocabulary.

=== "Right"

    ```text
    rollback           → detects the stack and dispatches internally
    deploy_status      → ArgoCD or Flux, same response shape
    what_changed       → events + deploys + pipelines
    ```

    The caller asks "how do I roll this back?". The server is what knows.

Grouping by **role** has the same flaw, more subtly. "SRE tool" and "Developer tool" suggest a partition, but `what_changed` serves all four roles equally. Role is a coverage lens — useful to check you served each audience — not a partitioning criterion.

---

## Granularity

The most common mistake is exposing primitives instead of answers.

| Granularity | Example | Problem |
|---|---|---|
| Too low | `kubectl_get`, `kubectl_describe`, `kubectl_logs` | The model must orchestrate 4 calls and correlate — burns context and gets the order wrong |
| Too high | `fix_everything` | Opaque, untestable, and the model cannot tell when to use it |
| Right | `debug_pod_crash` | One question, one call, already-correlated return |

The practical rule: **a tool should answer a question an operator would ask out loud.** "Why is this pod restarting?" is a tool. "Give me the describe" is a step inside it.

---

## Adapters: one exit point per protocol

```text
adapters/
├── http.py                   # fetch_json — the only place doing HTTP
├── shell.py                  # kubectl via subprocess, with a deadline
├── gitops/
│   ├── argocd.py             # REST API
│   └── flux.py               # CRDs via kubectl
└── observability/
    ├── prometheus.py
    └── loki.py
```

Centralizing is what makes it possible to apply timeout, retry and deadline consistently. `httpx.get()` scattered across the code means every call has its own failure behavior — and you only find out which ones in production.

```python
# the tool does not know whether it is ArgoCD or Flux
async def rollback(app: str, namespace: str) -> dict:
    stack = await detect_gitops(namespace)
    if stack == "argocd":
        return await argocd.rollback(app)
    # in Flux the desired state lives in git: return the steps,
    # do not write to the cluster
    return await flux.rollback_instructions(app, namespace)
```

---

## The return shape is a contract

Every diagnostic tool return should carry three fields:

```json
{
  "subject": "api-7d9f-xk2p",
  "complete": false,
  "blind_spots": ["loki: connection timeout"]
}
```

| Field | Why |
|---|---|
| `subject` | Signal scope — without it, [correlation goes wrong](rca.md) |
| `complete` | A thin report must not read as a healthy system |
| `blind_spots` | Says **which** source was missing, not merely that something was |

!!! tip "Write the return for its reader: the model"
    JSON nested five levels deep is token-expensive and easy to misread. Prefer
    flat structure, explicit keys and already-interpreted values — `"restarts": 47`
    is worth more than dumping the whole describe.

---

## Errors are returns, not exceptions

A tool that raises returns a stack trace to the client. Worse: the model tends to read that as "I could not" and try something else, losing the information about **why** it failed.

```python
# bad — the client receives noise
raise RuntimeError("403 Forbidden")

# good — the model knows what to do with this
return {
    "complete": False,
    "unreadable": ["rbac: 403 Forbidden listing ClusterRoleBindings"],
    "summary": "INCOMPLETE AUDIT — no permission to read bindings",
}
```

---

## Surface checklist

- [ ] Name describes the question, no vendor
- [ ] Docstring says what it does **and when to use it**
- [ ] One call answers one complete question
- [ ] Types and defaults declared in the schema
- [ ] One exit point per protocol, with a deadline
- [ ] Flat return carrying `subject`, `complete` and `blind_spots`
- [ ] Failure becomes a structured field, not an exception

---

## Next steps

- [Assisted Diagnosis](rca.md) — correlation and the causality graph
- [Agent Security](agent-security.md) — what happens when the tool writes
