---
title: "MCP troubleshooting server"
description: "An MCP server with 22 vendor-agnostic tools for Kubernetes, GitOps and observability troubleshooting."
---

<div class="case-hero">
  <span class="pf-eyebrow">Own project · 2026</span>
  <h1 class="case-title">Shortening the time between the question and the evidence</h1>
  <p class="case-lead">An MCP server exposing infrastructure diagnostics to an agent, without giving up authentication, least privilege and an honest error contract.</p>
  <div class="case-meta">
  <div><dt>Type</dt><dd>Own project</dd></div>
  <div><dt>Role</dt><dd>Author</dd></div>
  <div><dt>Language</dt><dd>Python 3.12</dd></div>
  <div><dt>Status</dt><dd>Active development</dd></div>
  </div>
</div>

<div class="case-score">
  <div><b class="is-known">22</b><small>Tools exposed</small></div>
  <div><b class="is-known">8</b><small>Agent modules</small></div>
  <div><b class="is-known">23</b><small>Test files</small></div>
  <div><b class="is-known">4</b><small>RBAC roles</small></div>
</div>

## The problem

In an incident that is not obvious, the largest slice of time is not fixing — it is gathering evidence. The operator opens Grafana, opens Loki, opens ArgoCD, runs `kubectl describe`, and only then starts forming a hypothesis.

Language agents could shorten that phase, but handing cluster access to an LLM raises three real problems: excessive credentials, unintended writes and injection through tool content.

## What I did

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>A surface organized by question, not by vendor</h4>
      <p>A tool named <code>rollback_argocd_app</code> leaks the vendor to every caller — including generated runbooks, which started suggesting a command that does not exist in Flux. The tool became <code>rollback</code>, reads the detected stack and dispatches internally.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>An error contract that tells transient failure from blind spot</h4>
      <p>Retry only on transient errors and only within the time budget; mutations never retry. What does not recover becomes an explicit <code>blind_spots</code> entry with <code>complete: false</code> — a thin report must not read as a healthy system.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Writes as an opt-in capability, in three layers</h4>
      <p><code>MCP_ALLOW_MUTATIONS</code> off by default, RBAC split into separate roles, and secret reads bound per namespace. A server that can roll back production is a different class of risk from one that only reads.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">4</span>
    <div class="case-step-body">
      <h4>Causality scoped per pod</h4>
      <p>Every signal declares what it is about. Two signals on different pods never explain each other — which avoids reporting two independent failures as cause and consequence.</p>
    </div>
  </div>
</div>

## How it ended up

<div class="case-flow">
  <span class="flow-label">From alert to evidence</span>
  <div class="flow-row">
    <div class="flow-box"><b>Alert</b><small>Prometheus</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box flow-box--accent"><b>devops-mcp</b><small>22 tools</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Agent</b><small>MCP client</small></div>
  </div>
  <div class="flow-row">
    <div class="flow-box"><b>Kubernetes</b><small>kubectl</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>GitOps</b><small>ArgoCD · Flux</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Observability</b><small>Loki · Jaeger · Tempo</small></div>
  </div>
</div>

## What changed

The report arrives with the evidence already correlated and states explicitly what it could **not** see. The operator still decides — what changed is that they start from assembled evidence instead of five open tabs.

More test code than source, containerized, with Kubernetes manifests and CI. Writes remain off by default.

<div class="case-ref">
  <span class="pf-eyebrow">The reference behind this work</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Anyone who wants to check the technical depth goes from here — that is what the 50,000 lines are for.</p>
  <div class="case-ref-links">
    <a href="../../domains/ai/mcp/">Model Context Protocol &#8594;</a>
    <a href="../../domains/ai/agents/">Agents & Tool Design &#8594;</a>
    <a href="../../domains/ai/rca/">Assisted Diagnosis &#8594;</a>
    <a href="../../domains/ai/agent-security/">Agent Security &#8594;</a>
  </div>
</div>

---

[&#8592; All work](index.md) | [Next case: live media and streaming &#8594;](midia-streaming.md)
