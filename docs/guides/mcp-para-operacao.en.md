---
title: "Guide: MCP Applied to Operations"
description: "Architecture decisions when exposing DevOps tooling to an agent over the Model Context Protocol — tool surface, causality scope, retries and write operations."
---

# MCP Applied to Operations

Giving an LLM access to your cluster is easy. Giving it **useful and safe** access is the real problem.

The Model Context Protocol (MCP) standardizes how a client — Claude, an IDE, a Slack bot — discovers and calls external tools. The spec solves transport and contract. It says nothing about the hard part: **which** tools to expose, at what granularity, and what to do when a data source does not answer.

This guide collects the architecture decisions that matter, drawn from building an MCP troubleshooting server for Developer, DevOps, DevSecOps and SRE.

---

## 1. First, clear up the word "agent"

The term carries baggage. In an MCP server, an agent usually is **not**:

- a separate process
- an on-demand pod
- an LLM with its own reasoning loop

In practice it is a **module that registers tools** — code grouping, nothing more. Calling a tool runs a function in the same process.

!!! warning "Why this matters"
    Model each agent as a process and you will pay orchestration, discovery and
    network costs to solve a file-organization problem. The reasoning loop already
    exists: it is the MCP client. Your server provides capability, not cognition.

Group agents by **domain cohesion** — everything that talks to GitOps in one module, everything that analyzes a local repository in another — because that reflects which dependencies each group drags along.

---

## 2. Organize the surface by question, not by technology

This is the decision that pays off most, and the easiest to get wrong.

The temptation is to name tools after what they call:

```text
rollback_argocd_app
rollback_flux_kustomization
get_argocd_sync_status
```

=== "The problem"

    The name leaks the vendor to **every** caller. That includes the LLM, which
    starts reasoning in terms of your current stack.

    The symptom shows up far from the cause: an auto-generated runbook starts
    suggesting `argocd app rollback` to a team running Flux — where that command
    does not exist. The tool taught the model the wrong vocabulary.

=== "The fix"

    One tool per **question**, detecting the stack and dispatching internally:

    ```text
    rollback          → ArgoCD: calls the API
                      → Flux:   returns the git revert steps
    deploy_status     → ArgoCD or Flux, same response shape
    what_changed      → cluster events + deploys + pipelines
    ```

    The caller asks "how do I roll this back?". The server is what knows the answer.

Organizing by **role** has the same flaw, more subtly. "SRE tool" and "Developer tool" suggest a partition, but `what_changed` serves all four roles equally. Role is a coverage lens — useful to check you covered each audience's questions — not a partitioning criterion.

---

## 3. Causality has a scope, and the scope is the pod

When a tool performs root cause analysis, it has to decide which signals explain which. This is where automated reports get dangerous: a wrong causality graph is worse than none, because it looks like reasoning.

The rule that works: **every signal declares what it is about.**

```json
{ "signal": "ImagePullBackOff", "subject": "api-7d9f-xk2p" }
{ "signal": "OOMKilled",        "subject": "api-6c8a-m4rt" }
{ "signal": "p99_latency_high", "subject": null }
```

A null `subject` means the signal belongs to the service or the whole namespace — a latency percentile, a sync failure, a saturation reason.

!!! danger "Two different pods never explain each other"
    During a rolling deploy, the new pod cannot pull its image and the old pod
    dies of its own OOM. These are **two independent failures**.

    A naive graph links them and reports the old pod's crash as a consequence of
    the registry. Whoever fixes the image tag solves half of it and finds the
    second pod still broken — now with no report explaining it.

Signals without a `subject` remain linkable in both directions, because there the link is real: memory pressure in the namespace explains a specific pod getting OOMKilled, and a crashing pod explains the service error rate. Within a single pod the chain still collapses — a failing liveness probe explains that pod's CrashLoop.

---

## 4. Transient failure and blind spot are different things

Every external HTTP call eventually fails. The question is telling apart what is worth retrying from what must be **reported as unknown**.

### What to retry

| Situation | Retry? | Why |
|---|---|---|
| Transport error, `429`, `502`, `503`, `504` | ✅ up to 3× | Transient by nature |
| `4xx` | ❌ | Caller error — retrying does not fix it |
| `500` | ❌ | Usually the query itself |
| Any mutation | ❌ | See below |

Short backoff with jitter (0.25s and 0.75s) covers the common case without becoming a wait.

### The rule that protects latency

> Only retry while elapsed time is still **below the timeout**.

Sources are queried in parallel and the report is only ready when the slowest responds. Retrying a call that **already timed out** would triple the whole diagnosis.

A refused connection fails in milliseconds — retrying costs nothing. A timeout is never retried. With this rule, a diagnosis with every source unreachable takes the same time it took before retries existed.

### Mutations never retry

A `503` on `sync` is ambiguous: it may have been accepted with the response lost. Retrying would apply the deploy twice.

### What does not recover becomes a blind spot

```json
{
  "complete": false,
  "blind_spots": ["loki: connection timeout", "datadog: 403 Forbidden"],
  "summary": "INCOMPLETE DIAGNOSIS — 2 sources did not respond"
}
```

!!! tip "A thin report is not a healthy service"
    Without this distinction, a source that is down becomes silence, and silence
    reads as "nothing wrong". The `complete` field exists to block exactly that
    reading.

---

## 5. In security, a false "nothing found" is worse than an error

The rule above weighs more in audit tools. An RBAC scan that could not read the cluster **must not** report an absence of findings.

The tool has to separate three states:

| State | Example | How to report |
|---|---|---|
| Answered, empty | CRD not installed, `NotFound` object | Legitimate empty, silently |
| Could not ask | `Forbidden`, expired token, API server down | `unreadable` + `complete: false` |
| Answered partially | Gatekeeper visible, constraints unreadable | Also incomplete |

The last case is the one that slips through most often. "Gatekeeper is installed and there are no violations" is a very different claim from "Gatekeeper is installed and I could not read the constraints".

Whenever there is any `unreadable`, the summary must open with **INCOMPLETE AUDIT** instead of asserting compliance.

---

## 6. Writing is a different class of risk

A server that reads the cluster and one that can roll back production are not the same system, and should not share a configuration standard.

```bash
# Off by default — without this, sync and rollback refuse
# before they ever reach the API
MCP_ALLOW_MUTATIONS=true
```

Three layers, not one:

1. **Explicit flag** — the write capability does not exist without it
2. **Separate RBAC** — the default binding is read-only; writing requires binding a separate ServiceAccount
3. **Strong token required** — the server refuses to start without a bearer token of minimum length

!!! note "Where desired state lives in git, do not write to the cluster"
    In Flux, `rollback` calls no API at all: the source of truth is the repository.
    The tool returns the `git revert` commands and the current revision.

    Writing straight to the cluster would work for a few seconds, until the
    reconciler undoes it — leaving the operator confused and git lying.

---

## 7. Design checklist

Before exposing an MCP server to an agent with access to your environment:

- [ ] Tools named by question, no vendor name on the surface
- [ ] Every diagnostic signal declares its scope (`subject`)
- [ ] Retry only on transient errors, and only within the time budget
- [ ] Mutations never retry
- [ ] An unreachable source becomes an explicit blind spot, never silence
- [ ] Security tools distinguish "empty" from "could not read"
- [ ] Writes off by default, with their own RBAC
- [ ] Authentication mandatory, no open development mode

---

## Next steps

The [MCP server tutorial](../tutorials/mcp-troubleshooting-server.md) walks through practical deployment: environment variables, local run, container and client connection.
