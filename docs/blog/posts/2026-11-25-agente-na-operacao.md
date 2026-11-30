---
date: 2026-11-25
authors:
  - leonardoscampos
categories:
  - AI
tags:
  - mcp
  - agents
  - sre
  - troubleshooting
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="ai">IA & Operação</span>
    <span class="post-read">25 nov 2026 · 7 min de leitura</span>
  </div>
  <h1 class="post-title">O que aprendi expondo operação a um agente</h1>
  <p class="post-lead">Construí um servidor MCP com 22 tools de troubleshooting. As decisões que mais pesaram não foram sobre o modelo — foram sobre nomes, escopo de sinal e o que devolver quando a fonte não responde.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infraestrutura · DevOps · SRE</span>
  </div>
</div>

A promessa é sedutora: o alerta dispara, o agente reúne a evidência, você chega no incidente com o contexto pronto. E funciona — mas não pelas razões que eu esperava.

<!-- more -->

## O nome da tool é prompt

Essa foi a lição mais cara, e descobri tarde.

Comecei com tools nomeadas pelo que elas chamavam:

```text
rollback_argocd_app
get_argocd_sync_status
```

Parece organizado. O problema aparece longe da causa: um runbook gerado começou a sugerir `argocd app rollback` para um ambiente que roda Flux, onde esse comando não existe.

O nome vazou o fornecedor para **todo** chamador, inclusive para o modelo, que passou a raciocinar dentro da minha stack atual. A correção foi reorganizar a superfície **por pergunta**:

```text
rollback   →  detecta o stack e despacha
           →  ArgoCD: chama a API
           →  Flux:   devolve os passos de git revert
```

Quem pergunta quer saber como reverter. Quem sabe a resposta é o servidor, não o chamador.

## "Agent" é uma palavra inflacionada

Esperava precisar de orquestração entre agentes. Não precisei.

No meu servidor, um agent é **um módulo Python que registra tools**. Não é processo separado, não é pod sob demanda, não é um LLM com loop próprio. Chamar uma tool executa uma função no mesmo processo.

O loop de raciocínio já existe: é o cliente. O servidor fornece capacidade, não cognição. Modelar cada agent como processo teria me custado descoberta, rede e orquestração para resolver um problema de organização de arquivo.

## Dois pods diferentes não se explicam

A parte mais difícil não foi reunir dado. Foi **não inventar relação entre dados**.

Rolling deploy em andamento: o pod novo não baixa a imagem, o pod velho morre de um OOM próprio, causado por um vazamento que já existia. São duas falhas independentes que coincidiram no relógio.

Meu grafo ligava as duas e reportava o crash do velho como consequência do registry. Quem lesse corrigia a tag da imagem, o deploy completava, e encontrava o segundo pod ainda quebrado — agora sem nenhum relatório explicando.

O diagnóstico não só errou. Ele **escondeu** a segunda falha.

A regra que resolveu: todo sinal declara sobre o que ele é. Dois sinais com `subject` diferente nunca se explicam. Sinal sem `subject` — um percentil, uma falha de sync — continua ligável, porque aí o vínculo é real.

## Silêncio é a pior resposta

As fontes são consultadas em paralelo e algumas falham. A tentação é devolver o que deu certo e seguir.

Não dá. Loki fora do ar vira "nenhum log relevante encontrado", e quem lê conclui que a aplicação está quieta.

```json
{
  "complete": false,
  "blind_spots": ["loki: connection timeout", "datadog: 403 Forbidden"],
  "root_cause": null
}
```

Quando há ponto cego, `root_cause` vira `null` em vez de apontar a melhor hipótese disponível. Causa raiz afirmada sobre evidência parcial é o pior produto possível de um motor de diagnóstico — pior que nenhum, porque parece raciocínio.

Em tool de segurança isso pesa mais: um "nada encontrado" falso **afirma conformidade**. Um erro apenas admite ignorância.

## Escrita é outra classe de sistema

Um servidor que lê o cluster e um que pode dar rollback em produção não são o mesmo sistema.

Três camadas, não uma: flag explícita desligada por padrão, RBAC em papéis separados, e aprovação humana na mutação. Leitura de secrets em todo o cluster equivale a cluster-admin na prática — secrets contêm token de ServiceAccount e credencial de cloud.

E tem a superfície nova: logs e anotações entram no contexto do modelo. Quem conseguir gravar numa anotação de pod consegue colocar texto lá. Não existe defesa completa contra isso hoje, então a camada que importa é **capacidade**, não detecção. Se o agente não pode escrever, injeção bem-sucedida vira, no máximo, relatório errado.

## O ganho real

Não é MTTR. É o tempo até a primeira evidência.

O agente não conserta nada e não decide nada. Ele encurta a fase de levantamento — abrir Grafana, abrir Loki, abrir ArgoCD, rodar `describe`, correlacionar na cabeça — que costuma ser a maior fatia do tempo num incidente que não é óbvio.

O operador continua decidindo. Só começa a decisão com a evidência na mão em vez de cinco abas abertas.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#mcp</span>
    <span class="post-tag">#agents</span>
    <span class="post-tag">#sre</span>
    <span class="post-tag">#troubleshooting</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; Todos os posts</a>
    <a href="../../../domains/ai/">Referência de IA &#8594;</a>
  </div>
</div>
