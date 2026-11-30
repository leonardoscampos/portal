---
date: 2026-11-30
authors:
  - leonardoscampos
categories:
  - Cloud
tags:
  - multi-cloud
  - architecture
  - consulting
  - terraform
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="cloud">Cloud</span>
    <span class="post-read">30 Nov 2026 · 6 min read</span>
  </div>
  <h1 class="post-title">Multi-cloud is not a strategy, it is a consequence</h1>
  <p class="post-lead">In eight years designing architecture for clients on AWS, Azure, GCP and Huawei, I have never seen a company choose multi-cloud. I have seen companies wake up multi-cloud.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infrastructure · DevOps · SRE</span>
  </div>
</div>

The slide says "multi-cloud strategy to avoid vendor lock-in". The reality is almost always simpler and less noble.

<!-- more -->

## How companies get there

| Path | What happened |
|---|---|
| **Acquisition** | They bought a company running on another provider |
| **Credits** | A provider offered large credits and one team took them |
| **Autonomous team** | Data engineering chose on its own, and nobody asked |
| **Client requirement** | A large contract demanded sovereignty or a specific region |
| **SaaS product** | The vendor you use only exists on one provider |

None of those is an architecture decision. They are accomplished facts that become an architecture problem **afterwards**.

That changes what you should do about it.

## The mistake: abstracting to the lowest common denominator

The instinctive reaction is to build a layer that hides the provider. Generic modules, neutral names, nothing specific leaking through.

The result is predictable: you lose what each provider does best and gain a layer nobody understands. You cannot use Spot the way AWS does it, nor GCP's identity model, nor Arc on Azure — because the abstraction has no room for them.

And the layer becomes the most fragile asset you own: code that is not a product, that nobody outside can maintain, and that breaks with every provider major.

## What works: standardize the process, not the resource

The boundary worth drawing sits higher up.

```text
the same on every provider
  ├─ how infrastructure is requested    (pull request)
  ├─ how it is approved                 (CI gate)
  ├─ how things are named and tagged    (written convention)
  ├─ how cost is measured               (mandatory tag)
  └─ how you learn it broke             (alerts in one place)

specific to each provider
  └─ the resource itself, with everything good about it
```

Terraform helps here, but not the way it is usually sold. The gain is not "the same code runs on any cloud" — that rarely happens and when it does it is bad. The gain is **the same workflow**: plan on the PR, controlled apply, remote state, review by code. The HCL differs per provider, and that is fine.

## The cost nobody puts on the invoice

Multi-cloud does not double the work. It multiplies it by something between two and three, and the excess sits in non-obvious places:

- **Networking.** Connecting two clouds is its own project, with egress cost that shows up on next month's bill.
- **Identity.** Federating access between providers is where the security holes live.
- **Expertise.** A good AWS engineer is not automatically a good Azure engineer, and pretending otherwise is expensive.
- **On-call.** Whoever is woken at three in the morning has to know how to operate both.

The third is the most underestimated. Real depth in two providers is rare; the common case is a team that is excellent on one and mediocre on the other — and mediocre is where the incident happens.

## The question I ask first

Before designing anything, just one: **which workload runs where, and why?**

If the answer contains "because of credits expiring next year", the right architecture may be planning the exit, not the coexistence. If it contains "because the client requires a local region", then it is permanent and the boundary is worth investing in.

Multi-cloud by accident that nobody owns is the worst possible configuration: you pay the cost of the complexity without ever having decided to pay it.

## The summary

Treat multi-cloud as what it usually is — a consequence of decisions made elsewhere, for other reasons — and you will design the right thing: uniform process, native resources, an explicit boundary, and a conscious decision about what is permanent and what is debt to clear.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#multi-cloud</span>
    <span class="post-tag">#architecture</span>
    <span class="post-tag">#consulting</span>
    <span class="post-tag">#terraform</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; All posts</a>
    <a href="../../../domains/cloud/">Cloud reference &#8594;</a>
  </div>
</div>
