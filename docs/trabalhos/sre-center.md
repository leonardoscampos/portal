---
title: "SRE Center — maturidade de observabilidade"
description: "Plataforma interna que mede lacuna de observabilidade contra baselines versionadas e calcula maturidade L1–L5 por recurso, time e domínio."
---

<div class="case-hero">
  <span class="pf-eyebrow">Projeto próprio · 2026</span>
  <h1 class="case-title">Tornar visível a lacuna de observabilidade, em vez de exigir conformidade</h1>
  <p class="case-lead">Plataforma multi-provedor que lê o estado real de Datadog, Prometheus, OpenTelemetry, AWS, GCP e Azure, compara contra baselines declaradas em YAML e devolve um nível de maturidade com direção — não um aprovado/reprovado.</p>
  <div class="case-meta">
  <div><dt>Tipo</dt><dd>Projeto próprio</dd></div>
  <div><dt>Papel</dt><dd>Autor</dd></div>
  <div><dt>Stack</dt><dd>Next.js · FastAPI · Python</dd></div>
  <div><dt>Estado</dt><dd>Desenvolvimento ativo</dd></div>
  </div>
</div>

<div class="case-score">
  <div><b class="is-known">6</b><small>Provedores integrados</small></div>
  <div><b class="is-known">8</b><small>Tecnologias com baseline</small></div>
  <div><b class="is-known">L1–L5</b><small>Escala de maturidade</small></div>
  <div><b class="is-known">3</b><small>Aplicações no monorepo</small></div>
</div>

## O problema

Padrão de observabilidade publicado em wiki não produz observabilidade. Um time não consegue responder *quantos dos meus serviços cumprem o padrão* sem auditar à mão, e "não conforme" trata igual quem está a 10% e a 90% do caminho.

Pior: planilha de conformidade já nasce desatualizada, e a distância entre o que a wiki diz e o que o ambiente faz não aparece em lugar nenhum.

## O que eu fiz

<div class="case-steps">
  <div class="case-step">
    <span class="case-step-n">1</span>
    <div class="case-step-body">
      <h4>Baseline como código, somente leitura</h4>
      <p>Um YAML por tecnologia — <code>kubernetes.yaml</code>, <code>postgres.yaml</code>, <code>kafka.yaml</code> — revisado por pull request. A API nunca escreve na baseline: se o padrão muda, muda num PR. Adicionar tecnologia é criar o arquivo; o carregador descobre pelo nome.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">2</span>
    <div class="case-step-body">
      <h4>Adapters que leem, em vez de formulário que pergunta</h4>
      <p>Um adapter por provedor, todos implementando a mesma interface e sem estado. A plataforma sabe que um serviço tem alerta porque foi olhar, não porque alguém marcou uma caixa — e por isso o dado nunca envelhece.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">3</span>
    <div class="case-step-body">
      <h4>Motor de lacuna separado do framework</h4>
      <p>Carregador de baseline, detector e pontuador em Python puro, sem dependência de web framework. A regra de negócio fica testável isolada, e os <em>routers</em> só chamam o motor.</p>
    </div>
  </div>
  <div class="case-step">
    <span class="case-step-n">4</span>
    <div class="case-step-body">
      <h4>Maturidade com direção, não veredito</h4>
      <p>Score de 0 a 100 mapeado em L1–L5, agregado por recurso, time e domínio. "Subir de L2 para L3 exige alerta de saturação nestes seis recursos" é tarefa; "não conforme" é bronca.</p>
    </div>
  </div>
</div>

## O que mudou

O padrão deixou de ser intenção e virou número que se pode abrir numa tela. Um gestor vê onde investir sem entender Prometheus; um engenheiro vê exatamente o que falta no serviço dele.

O desenho multi-provedor foi decisão de cobertura, não de tecnologia: time que usa Datadog não vai migrar porque a plataforma preferiria. Ou ela encontra cada time onde está, ou cobre metade da empresa.

## Como ficou

<div class="case-flow">
  <span class="flow-label">Da leitura do provedor ao score</span>
  <div class="flow-row">
    <div class="flow-box"><b>Datadog</b></div>
    <div class="flow-box"><b>Prometheus</b></div>
    <div class="flow-box"><b>OTel</b></div>
    <div class="flow-box"><b>AWS · GCP · Azure</b></div>
  </div>
  <div class="flow-row">
    <div class="flow-box flow-box--accent"><b>Adapters</b><small>estado real</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Detector</b><small>estado × baseline</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Scorer</b><small>0–100 · L1–L5</small></div>
    <span class="flow-arrow">&#8594;</span>
    <div class="flow-box"><b>Dashboard</b><small>heatmap por time</small></div>
  </div>
</div>

<div class="case-ref">
  <span class="pf-eyebrow">A referência por trás deste trabalho</span>
  <p class="work-desc" style="margin:0.5rem 0 0">Quem quiser conferir a profundidade técnica desce aqui — é para isso que as 50 mil linhas existem.</p>
  <div class="case-ref-links">
    <a href="../../domains/monitoring/">Monitoramento & Observabilidade &#8594;</a>
    <a href="../../domains/monitoring/prometheus/">Prometheus &#8594;</a>
    <a href="../../domains/monitoring/opentelemetry/">OpenTelemetry &#8594;</a>
    <a href="../../domains/monitoring/datadog/">Datadog &#8594;</a>
  </div>
</div>

---

[&#8592; Todos os trabalhos](index.md) | [Próximo caso: servidor MCP &#8594;](servidor-mcp.md)
