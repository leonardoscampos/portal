---
title: Live media and streaming
description: Live video and audio infrastructure on GCP: IaC, continuous delivery and observability with custom templates.
---

<div class="case-hero">
  <span class="pf-eyebrow">Live media and streaming · 4 years</span>
  <h1 class="case-title">Live media and streaming infrastructure on GCP</h1>
  <p class="case-lead">Live video and audio infrastructure on GCP: IaC, continuous delivery and observability with custom templates.</p>
  <div class="case-meta">
  <div><dt>Sector</dt><dd>Media and streaming</dd></div>
  <div><dt>Role</dt><dd>DevOps Engineer Sr</dd></div>
  <div><dt>Duration</dt><dd>4 years</dd></div>
  <div><dt>Team</dt><dd>&mdash;</dd></div>
  </div>
</div>

## The context

Live video and audio infrastructure has one characteristic that changes everything: **the peak does not wait and degradation is visible to the viewer**. There is no maintenance window during a broadcast.

## What I did

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>Infrastructure as code, per environment</h4>
      <p>Terraform and Ansible replacing manual provisioning.<!-- preencher: what the process was before and what became reproducible --></p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>Continuous delivery on GitLab CI</h4>
      <p>Pipelines from commit to production.<!-- preencher: how many services, which gates, what stopped being manual --></p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Observability with custom templates</h4>
      <p>Zabbix and Grafana covering the media estate, with templates built for video and audio streams — what the tool does not ship with.<!-- preencher: what you could see that was blind before --></p>
    </div>
  </div>
</div>

## How it ended up

<div class="case-flow">
  <span class="flow-label">Delivery and observation flow</span>
  <div class="flow-row">
    <div class="flow-box"><b>Commit</b><small>GitLab</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Pipeline</b><small>GitLab CI</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box flow-box--accent"><b>Terraform</b><small>provisions</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>GCP</b><small>media estate</small></div>
  </div>
  <div class="flow-row">
    <div class="flow-box"><b>Zabbix</b><small>custom templates</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Grafana</b><small>dashboards</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Alertmanager</b><small>on-call</small></div>
  </div>
</div>

<div class="case-ref">
  <span class="pf-eyebrow">The reference behind this work</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Anyone who wants to check the technical depth goes from here — that is what the 50,000 lines are for.</p>
  <div class="case-ref-links">
    <a href="../../domains/iac/terraform/">Terraform &#8594;</a>
    <a href="../../domains/cicd/gitlab-ci/">GitLab CI &#8594;</a>
    <a href="../../domains/monitoring/">Observability &#8594;</a>
    <a href="../../domains/gcp/">GCP &#8594;</a>
  </div>
</div>

<!-- TO EXPAND LATER:
     1. Reescreva o H1 com o resultado, não com a descrição do ambiente.
     2. Em 'O contexto', conte o estado quando você chegou.
     3. Acrescente '## O que mudou' com números reais. Sem número inventado.
-->

---

[&#8592; All work](index.md) | [Next case: multi-cloud consulting &#8594;](consultoria-multicloud.md)
