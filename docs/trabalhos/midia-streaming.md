---
title: Mídia e streaming ao vivo
description: Infraestrutura de vídeo e áudio ao vivo em GCP: IaC, entrega contínua e observabilidade com template próprio.
---

<div class="case-hero">
  <span class="pf-eyebrow">Mídia e streaming ao vivo · 4 anos</span>
  <h1 class="case-title">Infraestrutura de mídia e streaming ao vivo em GCP</h1>
  <p class="case-lead">Infraestrutura de vídeo e áudio ao vivo em GCP: IaC, entrega contínua e observabilidade com template próprio.</p>
  <div class="case-meta">
  <div><dt>Setor</dt><dd>Mídia e streaming</dd></div>
  <div><dt>Papel</dt><dd>DevOps Engineer Sr</dd></div>
  <div><dt>Duração</dt><dd>4 anos</dd></div>
  <div><dt>Time</dt><dd>&mdash;</dd></div>
  </div>
</div>

## O contexto

Infraestrutura de vídeo e áudio ao vivo tem uma característica que muda tudo: **o pico não espera e a degradação é visível para o espectador**. Não há janela de manutenção durante uma transmissão.

## O que eu fiz

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>Infraestrutura em código, por ambiente</h4>
      <p>Terraform e Ansible substituindo provisionamento manual.<!-- preencher: qual era o processo antes e o que passou a ser reproduzível --></p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>Entrega contínua no GitLab CI</h4>
      <p>Pipelines do commit à produção.<!-- preencher: quantos serviços, que gates, o que deixou de ser manual --></p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Observabilidade com template próprio</h4>
      <p>Zabbix e Grafana cobrindo o ambiente de mídia, com templates desenvolvidos para stream de vídeo e áudio — o que a ferramenta não traz de fábrica.<!-- preencher: o que você passou a enxergar que antes era cego --></p>
    </div>
  </div>
</div>

## Como ficou

<div class="case-flow">
  <span class="flow-label">Fluxo de entrega e observação</span>
  <div class="flow-row">
    <div class="flow-box"><b>Commit</b><small>GitLab</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Pipeline</b><small>GitLab CI</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box flow-box--accent"><b>Terraform</b><small>provisiona</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>GCP</b><small>ambiente de mídia</small></div>
  </div>
  <div class="flow-row">
    <div class="flow-box"><b>Zabbix</b><small>templates próprios</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Grafana</b><small>dashboards</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Alertmanager</b><small>plantão</small></div>
  </div>
</div>

<div class="case-ref">
  <span class="pf-eyebrow">A referência por trás deste trabalho</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Quem quiser conferir a profundidade técnica desce aqui — é para isso que as 50 mil linhas existem.</p>
  <div class="case-ref-links">
    <a href="../../domains/iac/terraform/">Terraform &#8594;</a>
    <a href="../../domains/cicd/gitlab-ci/">GitLab CI &#8594;</a>
    <a href="../../domains/monitoring/">Observabilidade &#8594;</a>
    <a href="../../domains/gcp/">GCP &#8594;</a>
  </div>
</div>

<!-- PARA EXPANDIR DEPOIS:
     1. Reescreva o H1 com o resultado, não com a descrição do ambiente.
     2. Em 'O contexto', conte o estado quando você chegou.
     3. Acrescente '## O que mudou' com números reais. Sem número inventado.
-->

---

[&#8592; Todos os trabalhos](index.md) | [Próximo caso: consultoria multi-cloud &#8594;](consultoria-multicloud.md)
