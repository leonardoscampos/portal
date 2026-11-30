---
title: "Servidor MCP de troubleshooting"
description: "Servidor MCP com 22 tools agnósticas de fornecedor para troubleshooting de Kubernetes, GitOps e observabilidade."
---

<div class="case-hero">
  <span class="pf-eyebrow">Projeto próprio · 2026</span>
  <h1 class="case-title">Reduzir o tempo entre a pergunta e a evidência num incidente</h1>
  <p class="case-lead">Um servidor MCP que expõe diagnóstico de infraestrutura a um agente, sem abrir mão de autenticação, menor privilégio e contrato de erro honesto.</p>
  <div class="case-meta">
  <div><dt>Tipo</dt><dd>Projeto próprio</dd></div>
  <div><dt>Papel</dt><dd>Autor</dd></div>
  <div><dt>Linguagem</dt><dd>Python 3.12</dd></div>
  <div><dt>Estado</dt><dd>Desenvolvimento ativo</dd></div>
  </div>
</div>

<div class="case-score">
  <div><b class="is-known">22</b><small>Tools expostas</small></div>
  <div><b class="is-known">8</b><small>Módulos de agent</small></div>
  <div><b class="is-known">23</b><small>Arquivos de teste</small></div>
  <div><b class="is-known">4</b><small>Papéis de RBAC</small></div>
</div>

## O problema

Num incidente que não é óbvio, a maior fatia do tempo não é consertar — é reunir evidência. O operador abre Grafana, abre Loki, abre ArgoCD, roda `kubectl describe`, e só então começa a formar hipótese.

Agentes de linguagem poderiam encurtar essa fase, mas dar acesso de cluster a um LLM levanta três problemas reais: credencial excessiva, escrita não intencional e injeção por conteúdo de ferramenta.

## O que eu fiz

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>Superfície organizada por pergunta, não por fornecedor</h4>
      <p>Uma tool chamada <code>rollback_argocd_app</code> vaza o fornecedor para todo chamador — inclusive para runbooks gerados, que passavam a sugerir um comando inexistente em Flux. A tool virou <code>rollback</code>, lê o stack detectado e despacha internamente.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>Contrato de erro que distingue falha transitória de ponto cego</h4>
      <p>Retry só em erro transitório e só dentro do orçamento de tempo; mutação nunca repete. O que não se recupera vira <code>blind_spots</code> explícito com <code>complete: false</code> — relatório magro não pode ser lido como sistema saudável.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Escrita como capacidade opt-in, em três camadas</h4>
      <p><code>MCP_ALLOW_MUTATIONS</code> desligado por padrão, RBAC dividido em papéis separados, e leitura de secrets vinculada por namespace. Um servidor que pode dar rollback em produção é outra classe de risco de um que só lê.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">4</span>
    <div class="case-step-body">
      <h4>Causalidade com escopo por pod</h4>
      <p>Cada sinal declara sobre o que ele é. Dois sinais sobre pods diferentes nunca explicam um ao outro — o que evita reportar duas falhas independentes como causa e consequência.</p>
    </div>
  </div>
</div>

## Como ficou

<div class="case-flow">
  <span class="flow-label">Do alerta à evidência</span>
  <div class="flow-row">
    <div class="flow-box"><b>Alerta</b><small>Prometheus</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box flow-box--accent"><b>devops-mcp</b><small>22 tools</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Agente</b><small>cliente MCP</small></div>
  </div>
  <div class="flow-row">
    <div class="flow-box"><b>Kubernetes</b><small>kubectl</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>GitOps</b><small>ArgoCD · Flux</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Observabilidade</b><small>Loki · Jaeger · Tempo</small></div>
  </div>
</div>

## O que mudou

O relatório chega com a evidência já correlacionada e diz explicitamente o que **não** conseguiu ver. O operador continua decidindo — o que mudou é que ele começa a decisão com a evidência reunida em vez de cinco abas abertas.

Mais código de teste que de fonte, containerizado, com manifests de Kubernetes e CI. A escrita segue desligada por padrão.

<div class="case-ref">
  <span class="pf-eyebrow">A referência por trás deste trabalho</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Quem quiser conferir a profundidade técnica desce aqui — é para isso que as 50 mil linhas existem.</p>
  <div class="case-ref-links">
    <a href="../../domains/ai/mcp/">Model Context Protocol &#8594;</a>
    <a href="../../domains/ai/agents/">Agents & Design de Tools &#8594;</a>
    <a href="../../domains/ai/rca/">Diagnóstico Assistido &#8594;</a>
    <a href="../../domains/ai/agent-security/">Segurança de Agentes &#8594;</a>
  </div>
</div>

---

[&#8592; Todos os trabalhos](index.md) | [Próximo caso: mídia e streaming &#8594;](midia-streaming.md)
