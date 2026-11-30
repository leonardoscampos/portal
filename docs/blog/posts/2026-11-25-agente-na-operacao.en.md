---
date: 2026-11-25
authors:
  - leonardoscampos
categories:
  - AI
tags:
  - mcp
  - agents
  - sre
  - troubleshooting
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="ai">AI & Operations</span>
    <span class="post-read">25 Nov 2026 · 7 min read</span>
  </div>
  <h1 class="post-title">What I learned exposing operations to an agent</h1>
  <p class="post-lead">I built an MCP server with 22 troubleshooting tools. The decisions that weighed most were not about the model — they were about names, signal scope, and what to return when a source does not answer.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infrastructure · DevOps · SRE</span>
  </div>
</div>

The promise is seductive: the alert fires, the agent gathers the evidence, you arrive at the incident with context ready. And it works — but not for the reasons I expected.

<!-- more -->

## The tool name is prompt

That was the most expensive lesson, and I found it late.

I started with tools named after what they called:

```text
rollback_argocd_app
get_argocd_sync_status
```

Looks organized. The problem shows up far from the cause: a generated runbook started suggesting `argocd app rollback` for an environment running Flux, where that command does not exist.

The name leaked the vendor to **every** caller, the model included, which then reasoned inside my current stack. The fix was reorganizing the surface **by question**:

```text
rollback   →  detects the stack and dispatches
           →  ArgoCD: calls the API
           →  Flux:   returns the git revert steps
```

Whoever asks wants to know how to roll back. Whoever knows the answer is the server, not the caller.

## "Agent" is an inflated word

I expected to need orchestration between agents. I did not.

In my server, an agent is **a Python module that registers tools**. Not a separate process, not an on-demand pod, not an LLM with its own loop. Calling a tool runs a function in the same process.

The reasoning loop already exists: it is the client. The server provides capability, not cognition. Modeling each agent as a process would have cost me discovery, networking and orchestration to solve a file-organization problem.

## Two different pods do not explain each other

The hardest part was not gathering data. It was **not inventing relationships between data**.

Rolling deploy under way: the new pod cannot pull its image, the old pod dies of its own OOM, caused by a leak that was already there. Two independent failures that coincided on the clock.

My graph linked them and reported the old pod's crash as a consequence of the registry. Whoever read it fixed the image tag, the deploy completed, and found the second pod still broken — now with no report explaining it.

The diagnosis did not merely get it wrong. It **hid** the second failure.

The rule that fixed it: every signal declares what it is about. Two signals with different `subject` never explain each other. A signal without a `subject` — a percentile, a sync failure — stays linkable, because there the relationship is real.

## Silence is the worst answer

Sources are queried in parallel and some fail. The temptation is to return what worked and move on.

You cannot. Loki being down becomes "no relevant logs found", and the reader concludes the application is quiet.

```json
{
  "complete": false,
  "blind_spots": ["loki: connection timeout", "datadog: 403 Forbidden"],
  "root_cause": null
}
```

When there is a blind spot, `root_cause` becomes `null` instead of pointing at the best available hypothesis. A root cause asserted on partial evidence is the worst possible output of a diagnostic engine — worse than none, because it looks like reasoning.

In a security tool it weighs more: a false "nothing found" **asserts compliance**. An error merely admits ignorance.

## Writing is a different class of system

A server that reads the cluster and one that can roll back production are not the same system.

Three layers, not one: an explicit flag off by default, RBAC in separate roles, and human approval on the mutation. Reading secrets cluster-wide is effectively cluster-admin — secrets hold ServiceAccount tokens and cloud credentials.

And there is the new surface: logs and annotations enter the model's context. Whoever can write into a pod annotation can put text there. There is no complete defense against that today, so the layer that matters is **capability**, not detection. If the agent cannot write, a successful injection becomes, at worst, a wrong report.

## The real gain

It is not MTTR. It is the time to first evidence.

The agent fixes nothing and decides nothing. It shortens the gathering phase — open Grafana, open Loki, open ArgoCD, run `describe`, correlate in your head — which is usually the largest slice of time in an incident that is not obvious.

The operator still decides. They just start the decision holding the evidence instead of five open tabs.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#mcp</span>
    <span class="post-tag">#agents</span>
    <span class="post-tag">#sre</span>
    <span class="post-tag">#troubleshooting</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; All posts</a>
    <a href="../../../domains/ai/">AI reference &#8594;</a>
  </div>
</div>
