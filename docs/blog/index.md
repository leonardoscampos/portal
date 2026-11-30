---
title: "Blog"
description: "Reflexões e lições aprendidas operando infraestrutura em produção."
hide:
  - toc
---

# Blog

Opiniões formadas operando infraestrutura em produção — o que funcionou, o que não funcionou e por quê.

---

<div class="post-list">

  <a href="posts/2026-11-28-nao-encontrei-vs-nao-consegui-olhar/" class="post-card">
    <div class="post-date"><b>28</b><span>nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="security">Segurança</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>"Não encontrei" e "não consegui olhar" não são a mesma coisa</h3>
      <p>A falha mais comum em pipeline de segurança: uma varredura que não conseguiu ler o alvo reporta igual a uma que leu e não achou nada.</p>
      <div class="post-tags">
      <span class="post-tag">#devsecops</span>
      <span class="post-tag">#vulnerabilidades</span>
      <span class="post-tag">#rbac</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-30-multi-cloud-consequencia/" class="post-card">
    <div class="post-date"><b>30</b><span>nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="cloud">Cloud</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>Multi-cloud não é estratégia, é consequência</h3>
      <p>Em oito anos desenhando arquitetura em AWS, Azure, GCP e Huawei, nunca vi uma empresa escolher multi-cloud. Vi empresas acordarem multi-cloud.</p>
      <div class="post-tags">
      <span class="post-tag">#multi-cloud</span>
      <span class="post-tag">#arquitetura</span>
      <span class="post-tag">#terraform</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-25-agente-na-operacao/" class="post-card">
    <div class="post-date"><b>25</b><span>nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="ai">IA & Operação</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>O que aprendi expondo operação a um agente</h3>
      <p>Construí um servidor MCP com 22 tools. As decisões que mais pesaram não foram sobre o modelo — foram sobre nomes, escopo de sinal e o que devolver quando a fonte não responde.</p>
      <div class="post-tags">
      <span class="post-tag">#mcp</span>
      <span class="post-tag">#agents</span>
      <span class="post-tag">#sre</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-21-medir-antes-de-mandar/" class="post-card">
    <div class="post-date"><b>21</b><span>nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="platform">Platform Engineering</span>
        <span class="post-read">7 min</span>
      </div>
      <h3>Medir antes de mandar</h3>
      <p>"Todo serviço precisa ter SLO" numa wiki não produz um SLO sequer. Construí uma plataforma que mede a distância até o padrão em vez de exigi-lo.</p>
      <div class="post-tags">
      <span class="post-tag">#platform-engineering</span>
      <span class="post-tag">#maturidade</span>
      <span class="post-tag">#slo</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-11-18-zabbix-nao-e-legado/" class="post-card">
    <div class="post-date"><b>18</b><span>nov 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="observability">Observabilidade</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>Zabbix não é legado</h3>
      <p>Toda vez que monto observabilidade num parque heterogêneo, alguém sugere trocar Zabbix por Prometheus. Quase sempre a troca resolve metade do problema e cria outra metade.</p>
      <div class="post-tags">
      <span class="post-tag">#zabbix</span>
      <span class="post-tag">#prometheus</span>
      <span class="post-tag">#monitoramento</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-05-20-terraform-em-escala/" class="post-card">
    <div class="post-date"><b>20</b><span>mai 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="iac">IaC</span>
        <span class="post-read">5 min</span>
      </div>
      <h3>Terraform em Escala</h3>
      <p>Depois de gerenciar Terraform em múltiplos times e provedores, aprendi que a maioria dos problemas não vem do HCL — vem da organização.</p>
      <div class="post-tags">
      <span class="post-tag">#terraform</span>
      <span class="post-tag">#aws</span>
      <span class="post-tag">#multi-cloud</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-05-10-gitops-com-argocd/" class="post-card">
    <div class="post-date"><b>10</b><span>mai 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="containers">Containers & IaC</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>GitOps com ArgoCD</h3>
      <p>A ideia é simples: o Git é a única fonte de verdade para o estado do cluster. Qualquer divergência é detectada e corrigida.</p>
      <div class="post-tags">
      <span class="post-tag">#gitops</span>
      <span class="post-tag">#argocd</span>
      <span class="post-tag">#kubernetes</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

  <a href="posts/2026-04-28-slos-na-pratica/" class="post-card">
    <div class="post-date"><b>28</b><span>abr 2026</span></div>
    <div class="post-body">
      <div class="post-meta">
        <span class="post-cat" data-c="observability">Observabilidade</span>
        <span class="post-read">6 min</span>
      </div>
      <h3>SLOs na Prática</h3>
      <p>A maioria dos times monitora tudo e ainda descobre problema pela reclamação do usuário. O problema não é falta de métrica, é falta de foco.</p>
      <div class="post-tags">
      <span class="post-tag">#slo</span>
      <span class="post-tag">#sre</span>
      <span class="post-tag">#prometheus</span>
      </div>
      <span class="post-more">Ler &#8594;</span>
    </div>
  </a>

</div>
