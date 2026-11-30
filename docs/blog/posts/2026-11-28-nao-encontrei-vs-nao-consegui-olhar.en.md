---
date: 2026-11-28
authors:
  - leonardoscampos
categories:
  - Security
tags:
  - devsecops
  - vulnerabilities
  - rbac
  - auditing
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="security">Security</span>
    <span class="post-read">28 Nov 2026 · 7 min read</span>
  </div>
  <h1 class="post-title">"Nothing found" and "couldn't look" are not the same thing</h1>
  <p class="post-lead">It is the most common failure I see in security pipelines, and the most dangerous: a scan that could not read its target reports exactly like one that read it and found nothing.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infrastructure · DevOps · SRE</span>
  </div>
</div>

A scanner returns zero findings. The pipeline goes green. The team moves on.

The question almost nobody asks: **zero findings because it is clean, or zero findings because the scanner saw nothing?**

<!-- more -->

## Three answers collapsed into one

Every audit tool operates over three possible states, and most collapse all of them into "ok":

| State | Example | What it means |
|---|---|---|
| **Answered, empty** | CRD not installed, object does not exist | Legitimate. There is nothing to find. |
| **Could not ask** | `403 Forbidden`, expired token, API down | Unknown. Anything could be there. |
| **Answered partially** | List visible, items unreadable | Worst of both. It looks complete. |

The third is the one that slips through most. "Gatekeeper is installed and there are no violations" is a very different claim from "Gatekeeper is installed and I could not read the constraints" — and both come out of the report as the same green line.

## Why this is worse in security than anywhere else

In a performance diagnosis, an incomplete report costs time: you investigate again.

In security, an incomplete report **asserts compliance**. Someone ticks the item on the audit sheet, the release passes the gate, and the debt becomes invisible until somebody exploits it.

> An error admits ignorance. A false "nothing found" asserts something you never verified.

The asymmetry is brutal: a false positive costs half an hour of investigation. A false negative costs the incident.

## How it happens in practice

The three most common routes:

**Insufficient permission treated as an empty list.** The scanner runs with a ServiceAccount that cannot read certain namespaces. The API returns `403`, the client library returns an empty list, the code iterates over zero items and concludes everything is fine.

**Timeout swallowed in a `try/except`.** The source is slow, the exception is caught "so the pipeline does not break", and absence of data becomes absence of problem.

**Missing tool.** The step calls `trivy`, the binary is not in the image, the command fails, and a `|| true` in the script saves the pipeline from going red. I have seen that exact `|| true` survive for months.

Note that **none of the three is a security logic bug**. They are engineering decisions made so the pipeline would not break — and they turn the pipeline into a tool that never breaks and never warns.

## The contract that fixes it

Any audit tool's output needs to carry three fields, not one:

```json
{
  "findings": [],
  "complete": false,
  "unreadable": [
    "rbac: 403 Forbidden listing ClusterRoleBindings",
    "gatekeeper: constraints unreadable in namespace prod"
  ],
  "summary": "INCOMPLETE AUDIT — 2 sources could not be read"
}
```

Three rules on top of that:

1. **Empty `findings` with `complete: false` is never a success.** The pipeline gate looks at `complete`, not at the list length.
2. **The summary changes its wording.** Whenever there is any `unreadable`, it opens with *incomplete audit* instead of asserting compliance. People who skim read the summary.
3. **`unreadable` says which source and why.** "Failed" is not actionable; `403 on ClusterRoleBindings` sends someone to fix the RBAC.

## The edge case that fools people most

Partial reads. The scanner can list the objects but cannot read the contents of some.

That one is worst because the report looks like it worked: it has data, structure, counts. The absence sits inside the items, not in their place.

The rule I apply: **if any item in a set was unreadable, the whole set is incomplete.** There is no "90% audited" in a gate — either you verified that dimension or you did not.

## Where else this applies

I implemented this contract in an MCP troubleshooting server, where the same principle shows up outside security: an observability source that did not answer becomes an explicit blind spot, and root cause comes back as `null` instead of the best available hypothesis.

But it is in security that it stops being good practice and becomes a requirement. A vulnerability report with no distinction between empty and blind is worse than no report — because at least nobody mistakes the absence of a report for being secure.

## The thirty-second test

Take your favorite scanner, remove read permission on one namespace, and run it again.

If the pipeline stays green, you do not have a scan. You have a rubber stamp.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#devsecops</span>
    <span class="post-tag">#vulnerabilities</span>
    <span class="post-tag">#rbac</span>
    <span class="post-tag">#auditing</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; All posts</a>
    <a href="../../../domains/security/">Security reference &#8594;</a>
  </div>
</div>
