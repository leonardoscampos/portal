---
date: 2026-11-21
authors:
  - leonardoscampos
categories:
  - Platform
tags:
  - platform-engineering
  - observability
  - maturity
  - slo
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="platform">Platform Engineering</span>
    <span class="post-read">21 Nov 2026 · 7 min read</span>
  </div>
  <h1 class="post-title">Measure before you mandate</h1>
  <p class="post-lead">"Every service must have an SLO" on a wiki page produces exactly zero SLOs. I built a platform that, instead of demanding the standard, measures the distance to it — and the number does the work the announcement did not.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infrastructure · DevOps · SRE</span>
  </div>
</div>

Every platform team goes through this. Someone writes the observability standard, publishes it on a wiki, announces it in the channel. Six months later half the services still have no alerting, and nobody knows exactly which half.

The problem is not that the standard is wrong. It is that **a mandate without measurement is an opinion**.

<!-- more -->

## Why the announcement does not work

Three reasons, all predictable:

- **Nobody knows where they stand.** A team cannot answer "how many of my services meet the standard?" without auditing by hand.
- **There is no direction.** "Non-compliant" is binary and demoralizing. A team 80% of the way gets the same red as one that never started.
- **The standard ages in silence.** The wiki says one thing, reality became another, and the distance between them shows up nowhere.

The conclusion I reached: the platform's job is not to demand compliance. It is to **make the gap visible** and let it bother people.

## The design

I built the **SRE Center** on four pieces:

```text
YAML baselines  →  the standard, versioned and reviewed as code
adapters        →  read the real state from each provider
detector        →  compares state against baseline
scorer          →  0–100 and a maturity level, L1–L5
```

The order matters. None of it asks anyone anything.

## The baseline is code, and it is read-only

The standard lives in one YAML per technology — `kubernetes.yaml`, `postgres.yaml`, `kafka.yaml`. Reviewed by pull request, like anything else that matters.

One rule that felt pedantic at first and proved its worth later: **the API never writes to the baseline.** It is a read-only source of truth. If the standard changes, it changes in a PR someone reviews — never through an endpoint somebody called on a Tuesday.

Without that, "the standard" becomes whatever the last person configured in the UI, and you are back to the wiki, only worse.

The good side effect: adding a technology means creating a YAML. The loader discovers it by filename; no code changes.

## Detect, do not ask

The second principle is what separates a platform from a spreadsheet: **no team fills in a form**.

The adapters read real state from Datadog, Prometheus, OpenTelemetry, AWS, GCP and Azure. If a service has alerting configured, the platform knows because it went and looked — not because someone ticked a box.

That has a practical consequence I underestimated: **the data is never stale**. A compliance spreadsheet is out of date the day after it is filled in. Continuous scanning does not have that problem.

And it forces multi-provider from day one. Team A uses Datadog, team B uses Prometheus, and neither will migrate because the platform would prefer it. Either it meets both where they are, or it covers half the company.

## L1 to L5, not pass/fail

The choice that most changed how it was received: the result is not boolean.

| | |
|---|---|
| **Binary** | "non-compliant" — the same for someone at 10% and at 90% |
| **Maturity** | "L3" — you are here, the next step is this |

A number with direction changes the conversation. "Going from L2 to L3 requires saturation alerting on these six resources" is a task. "Non-compliant" is a telling-off.

And the score aggregates: per resource, per team, per domain. A manager sees where to invest without needing to understand Prometheus; an engineer sees exactly what is missing from their service.

## What I would do differently

**Start with fewer technologies.** The temptation is to cover everything — Kubernetes, EC2, ASG, Postgres, MySQL, Redis, Kafka, RabbitMQ. It would have been better to get two right and expand, because each new baseline is a conversation about what counts as "good" in that technology, and that conversation is slower than the code.

**Measure adoption of the platform itself.** Ironic: I built something to measure maturity and never instrumented who looks at it, how often, and whether the score rises afterwards. A platform with no usage telemetry is exactly the mistake it exists to point out.

## The summary

An internal platform does not win on authority. It wins by making visible something the team already wanted to know and had no way to find out.

If your observability standard lives on a wiki, you do not have a standard — you have an intention. The standard starts existing the day someone can open a screen and see how far there is to go.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#platform-engineering</span>
    <span class="post-tag">#observability</span>
    <span class="post-tag">#maturity</span>
    <span class="post-tag">#slo</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; All posts</a>
    <a href="../../../domains/monitoring/">Observability reference &#8594;</a>
  </div>
</div>
