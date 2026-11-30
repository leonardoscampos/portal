---
title: "Blog"
description: "Reflections and lessons learned running infrastructure in production."
hide:
  - toc
---

# Blog

Opinions formed running infrastructure in production — what worked, what did not, and why.

---

<div class="post-list">

  <a href="posts/2026-11-28-nao-encontrei-vs-nao-consegui-olhar/" class="post-card">
    <div class="post-date"><b>28</b><span>Nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="security">Security</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>"Nothing found" and "couldn't look" are not the same thing</h3>
      <p>The most common failure in security pipelines: a scan that could not read its target reports just like one that read it and found nothing.</p>
      <div class="post-tags">
      <span class="post-tag">#devsecops</span>
      <span class="post-tag">#vulnerabilities</span>
      <span class="post-tag">#rbac</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-30-multi-cloud-consequencia/" class="post-card">
    <div class="post-date"><b>30</b><span>Nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="cloud">Cloud</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>Multi-cloud is not a strategy, it is a consequence</h3>
      <p>In eight years designing architecture on AWS, Azure, GCP and Huawei, I never saw a company choose multi-cloud. I saw companies wake up multi-cloud.</p>
      <div class="post-tags">
      <span class="post-tag">#multi-cloud</span>
      <span class="post-tag">#architecture</span>
      <span class="post-tag">#terraform</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-25-agente-na-operacao/" class="post-card">
    <div class="post-date"><b>25</b><span>Nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="ai">AI & Operations</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>What I learned exposing operations to an agent</h3>
      <p>I built an MCP server with 22 tools. The decisions that weighed most were not about the model — they were about names, signal scope, and what to return when a source does not answer.</p>
      <div class="post-tags">
      <span class="post-tag">#mcp</span>
      <span class="post-tag">#agents</span>
      <span class="post-tag">#sre</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-21-medir-antes-de-mandar/" class="post-card">
    <div class="post-date"><b>21</b><span>Nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="platform">Platform Engineering</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>Measure before you mandate</h3>
      <p>"Every service must have an SLO" on a wiki produces exactly zero SLOs. I built a platform that measures the distance to the standard instead of demanding it.</p>
      <div class="post-tags">
      <span class="post-tag">#platform-engineering</span>
      <span class="post-tag">#maturity</span>
      <span class="post-tag">#slo</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-18-zabbix-nao-e-legado/" class="post-card">
    <div class="post-date"><b>18</b><span>Nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="observability">Observability</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>Zabbix is not legacy</h3>
      <p>Every time I set up observability over a heterogeneous estate, someone suggests replacing Zabbix with Prometheus. The swap usually solves half the problem and creates the other half.</p>
      <div class="post-tags">
      <span class="post-tag">#zabbix</span>
      <span class="post-tag">#prometheus</span>
      <span class="post-tag">#monitoring</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-05-20-terraform-em-escala/" class="post-card">
    <div class="post-date"><b>20</b><span>May 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="iac">IaC</span>
        <span class="post-read">5 min</span>
      </div>
      <h3>Terraform at Scale</h3>
      <p>After managing Terraform across multiple teams and providers, I learned that most problems do not come from HCL — they come from organization.</p>
      <div class="post-tags">
      <span class="post-tag">#terraform</span>
      <span class="post-tag">#aws</span>
      <span class="post-tag">#multi-cloud</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-05-10-gitops-com-argocd/" class="post-card">
    <div class="post-date"><b>10</b><span>May 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="containers">Containers & IaC</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>GitOps with ArgoCD</h3>
      <p>The idea is simple: Git is the single source of truth for cluster state. Any divergence is detected and corrected.</p>
      <div class="post-tags">
      <span class="post-tag">#gitops</span>
      <span class="post-tag">#argocd</span>
      <span class="post-tag">#kubernetes</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-04-28-slos-na-pratica/" class="post-card">
    <div class="post-date"><b>28</b><span>Apr 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="observability">Observability</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>SLOs in Practice</h3>
      <p>Most teams monitor everything and still find out about problems from user complaints. The problem is not a lack of metrics, it is a lack of focus.</p>
      <div class="post-tags">
      <span class="post-tag">#slo</span>
      <span class="post-tag">#sre</span>
      <span class="post-tag">#prometheus</span>
      </div>
      <span class="post-more">Read &#8594;</span>
    </div>
  </a>

</div>
