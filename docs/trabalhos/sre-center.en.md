---
title: "SRE Center — observability maturity"
description: "An internal platform that measures observability gaps against versioned baselines and computes L1–L5 maturity per resource, team and domain."
---

<div class="case-hero">
  <span class="pf-eyebrow">Own project · 2026</span>
  <h1 class="case-title">Making the observability gap visible, instead of demanding compliance</h1>
  <p class="case-lead">A multi-provider platform that reads real state from Datadog, Prometheus, OpenTelemetry, AWS, GCP and Azure, compares it against baselines declared in YAML, and returns a maturity level with direction — not a pass/fail.</p>
  <div class="case-meta">
  <div><dt>Type</dt><dd>Own project</dd></div>
  <div><dt>Role</dt><dd>Author</dd></div>
  <div><dt>Stack</dt><dd>Next.js · FastAPI · Python</dd></div>
  <div><dt>Status</dt><dd>Active development</dd></div>
  </div>
</div>

<div class="case-score">
  <div><b class="is-known">6</b><small>Providers integrated</small></div>
  <div><b class="is-known">8</b><small>Technologies with baselines</small></div>
  <div><b class="is-known">L1–L5</b><small>Maturity scale</small></div>
  <div><b class="is-known">3</b><small>Apps in the monorepo</small></div>
</div>

## The problem

An observability standard published on a wiki does not produce observability. A team cannot answer *how many of my services meet the standard* without auditing by hand, and "non-compliant" treats someone at 10% the same as someone at 90%.

Worse: a compliance spreadsheet is born out of date, and the distance between what the wiki says and what the environment does shows up nowhere.

## What I did

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>Baseline as code, read-only</h4>
      <p>One YAML per technology — <code>kubernetes.yaml</code>, <code>postgres.yaml</code>, <code>kafka.yaml</code> — reviewed by pull request. The API never writes to the baseline: if the standard changes, it changes in a PR. Adding a technology means creating the file; the loader discovers it by name.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>Adapters that read, instead of forms that ask</h4>
      <p>One adapter per provider, all implementing the same interface and stateless. The platform knows a service has alerting because it went and looked, not because someone ticked a box — which is why the data never goes stale.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Gap engine separate from the framework</h4>
      <p>Baseline loader, detector and scorer in pure Python, with no web framework dependency. Business logic stays testable in isolation, and the routers only call the engine.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">4</span>
    <div class="case-step-body">
      <h4>Maturity with direction, not a verdict</h4>
      <p>A 0–100 score mapped onto L1–L5, aggregated per resource, team and domain. "Going from L2 to L3 requires saturation alerting on these six resources" is a task; "non-compliant" is a telling-off.</p>
    </div>
  </div>
</div>

## What changed

The standard stopped being an intention and became a number you can open on a screen. A manager sees where to invest without understanding Prometheus; an engineer sees exactly what is missing from their service.

The multi-provider design was a coverage decision, not a technology one: a team on Datadog will not migrate because the platform would prefer it. Either it meets each team where they are, or it covers half the company.

## How it ended up

<div class="case-flow">
  <span class="flow-label">From provider read to score</span>
  <div class="flow-row">
    <div class="flow-box"><b>Datadog</b></div>
    <div class="flow-box"><b>Prometheus</b></div>
    <div class="flow-box"><b>OTel</b></div>
    <div class="flow-box"><b>AWS · GCP · Azure</b></div>
  </div>
  <div class="flow-row">
    <div class="flow-box flow-box--accent"><b>Adapters</b><small>real state</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Detector</b><small>state × baseline</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Scorer</b><small>0–100 · L1–L5</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Dashboard</b><small>heatmap per team</small></div>
  </div>
</div>

<div class="case-ref">
  <span class="pf-eyebrow">The reference behind this work</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Anyone who wants to check the technical depth goes from here — that is what the 50,000 lines are for.</p>
  <div class="case-ref-links">
    <a href="../../domains/monitoring/">Monitoring & Observability &#8594;</a>
    <a href="../../domains/monitoring/prometheus/">Prometheus &#8594;</a>
    <a href="../../domains/monitoring/opentelemetry/">OpenTelemetry &#8594;</a>
    <a href="../../domains/monitoring/datadog/">Datadog &#8594;</a>
  </div>
</div>

---

[&#8592; All work](index.md) | [Next case: MCP server &#8594;](servidor-mcp.md)
