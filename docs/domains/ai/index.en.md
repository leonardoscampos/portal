---
title: AI & Assisted Operations
description: Agents, Model Context Protocol and assisted diagnosis applied to infrastructure operations — with the contract rigor production demands.
hide:
  - toc
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations</span>
    <h1 class="dph-title">AI &amp; Assisted Operations</h1>
    <p class="dph-desc">Language models do not replace the operator — they shorten the time between the question and the evidence. This domain covers how to expose infrastructure tooling to an agent without giving up authentication, least privilege and an honest error contract. The focus is operations: diagnosis, alert correlation and incident response.</p>
    <div class="dph-badges">
      <a href="mcp/" class="tech-badge">Model Context Protocol</a>
      <a href="agents/" class="tech-badge">Agents &amp; Tools</a>
      <a href="rca/" class="tech-badge">Assisted Diagnosis</a>
      <a href="aiops/" class="tech-badge">AIOps &amp; Correlation</a>
      <a href="agent-security/" class="tech-badge">Agent Security</a>
      <a href="runbooks/" class="tech-badge">Runbooks &amp; Response</a>
    </div>
  </div>
</div>

---

<div class="section-nav-grid">
  <a href="mcp/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M6,4H18V6H20V8H22V10H20V14H22V16H20V18H18V20H16V22H14V20H10V22H8V20H6V18H4V16H2V14H4V10H2V8H4V6H6V4M8,8V16H16V8H8M10,10H14V14H10V10Z"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">Model Context Protocol</span>
      <span class="snc-desc">Primitives, SSE transport and the call lifecycle — and what the protocol leaves out.</span>
      <div class="snc-badges"><span class="tech-badge">MCP</span><span class="tech-badge">SSE</span><span class="tech-badge">FastMCP</span><span class="tech-badge">JSON-RPC</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
  <a href="agents/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M21.71,20.29L20.29,21.71A1,1 0 0,1 18.88,21.71L7,9.85A4,4 0 0,1 2.15,5.15L5,8L8,5L5.15,2.15A4,4 0 0,1 9.85,7L21.71,18.88A1,1 0 0,1 21.71,20.29Z"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">Agents &amp; Tool Design</span>
      <span class="snc-desc">A surface organized by question, not by vendor. Granularity and adapters.</span>
      <div class="snc-badges"><span class="tech-badge">Tool design</span><span class="tech-badge">Python</span><span class="tech-badge">Adapters</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
  <a href="rca/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M11,6H13V11H18V13H13V18H11V13H6V11H11V6Z"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">Assisted Diagnosis</span>
      <span class="snc-desc">Causality graph scoped per pod, root cause versus contributing factor.</span>
      <div class="snc-badges"><span class="tech-badge">RCA</span><span class="tech-badge">Causality</span><span class="tech-badge">Blind spots</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
  <a href="aiops/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M21,19V20H3V19L5,17V11C5,7.9 7.03,5.17 10,4.29C10,4.19 10,4.1 10,4A2,2 0 0,1 12,2A2,2 0 0,1 14,4C14,4.1 14,4.19 14,4.29C16.97,5.17 19,7.9 19,11V17L21,19M14,21A2,2 0 0,1 12,23A2,2 0 0,1 10,21"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">AIOps &amp; Correlation</span>
      <span class="snc-desc">Alert noise, grouping by probable cause, and where rules still beat models.</span>
      <div class="snc-badges"><span class="tech-badge">Alertmanager</span><span class="tech-badge">Prometheus</span><span class="tech-badge">Zabbix</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
  <a href="agent-security/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M12,1L3,5V11C3,16.55 6.84,21.74 12,23C17.16,21.74 21,16.55 21,11V5L12,1M12,7A3,3 0 0,1 15,10A3,3 0 0,1 12,13A3,3 0 0,1 9,10A3,3 0 0,1 12,7M17.13,17C15.92,18.85 14.11,20.24 12,20.92C9.89,20.24 8.08,18.85 6.87,17C6.53,16.5 6.24,16 6,15.47C6,13.82 8.71,12.47 12,12.47C15.29,12.47 18,13.79 18,15.47C17.76,16 17.47,16.5 17.13,17Z"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">Agent Security</span>
      <span class="snc-desc">Least-privilege RBAC, opt-in writes and injection through tool content.</span>
      <div class="snc-badges"><span class="tech-badge">RBAC</span><span class="tech-badge">Least privilege</span><span class="tech-badge">Hardening</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
  <a href="runbooks/" class="section-nav-card">
    <div class="snc-icon"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M21,4H3A2,2 0 0,0 1,6V19A2,2 0 0,0 3,21H21A2,2 0 0,0 23,19V6A2,2 0 0,0 21,4M3,19V6H11V19H3M21,19H13V6H21V19M14,9.5H20V11H14V9.5M14,12H20V13.5H14V12M14,14.5H20V16H14V14.5Z"/></svg></div>
    <div class="snc-body">
      <span class="snc-label">Runbooks &amp; Response</span>
      <span class="snc-desc">Mitigation with cited evidence, measurable verification, propose over execute.</span>
      <div class="snc-badges"><span class="tech-badge">Runbooks</span><span class="tech-badge">Post-mortem</span><span class="tech-badge">SRE</span></div>
    </div>
    <span class="snc-arrow">&#8594;</span>
  </a>
</div>

---

## Where to start

If you have never exposed tooling to an agent, start with the [MCP applied to operations guide](../../guides/mcp-para-operacao.md), which collects the architecture decisions, then follow the [practical tutorial](../../tutorials/mcp-troubleshooting-server.md).

!!! warning "An honest note on maturity"
    This is the newest area of the portal and the fastest moving. The decisions
    documented here come from hands-on implementation and established operational
    practice — not from speculation about what models might someday do. Where
    something has not been validated in production long enough, the page says so.
