---
date: 2026-11-18
authors:
  - leonardoscampos
categories:
  - Observability
tags:
  - zabbix
  - prometheus
  - monitoramento
  - multi-cloud
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="observability">Observabilidade</span>
    <span class="post-read">18 nov 2026 · 6 min de leitura</span>
  </div>
  <h1 class="post-title">Zabbix não é legado</h1>
  <p class="post-lead">Toda vez que monto observabilidade num parque heterogêneo, a conversa começa com alguém sugerindo trocar Zabbix por Prometheus. Quase sempre a troca resolve metade do problema e cria outra metade.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infraestrutura · DevOps · SRE</span>
  </div>
</div>

Não é defesa nostálgica. Prometheus é melhor em quase tudo que envolve aplicação moderna em Kubernetes: modelo dimensional, PromQL, service discovery, ecossistema. Se o seu parque é cloud-native inteiro, use Prometheus e não leia o resto.

O problema é que **a maioria dos parques reais não é cloud-native inteiro**.

<!-- more -->

## O que o modelo pull assume

Prometheus funciona raspando endpoints HTTP. Isso embute três premissas:

- o alvo **expõe** métrica em formato aberto
- o alvo é **alcançável** pelo servidor, em rede
- o alvo vive tempo suficiente para ser descoberto e raspado

Num cluster, as três valem. Fora dele, nem sempre.

Um storage de fabricante que só fala SNMP não expõe `/metrics`. Um appliance de rede atrás de NAT não é alcançável. Um switch, um nobreak, um servidor físico num datacenter remoto, um banco Oracle de dez anos atrás — nenhum desses vai ganhar exporter porque você quer.

Existe exporter para quase tudo, é verdade. Mas aí você trocou "um agente que coleta" por "doze exporters que você hospeda, atualiza e monitora". O exporter vira infraestrutura, e infraestrutura que cai sem ninguém ver.

## Onde o Zabbix ainda ganha

| Situação | Por quê |
|---|---|
| **SNMP e IPMI** | Suporte de primeira classe, não adaptação |
| **Alvo atrás de NAT** | Agente em modo ativo inverte a direção da conexão |
| **Parque heterogêneo** | Um sistema cobre switch, VM, appliance e banco |
| **Descoberta de baixo nível** | Interface de rede e sistema de arquivos aparecem sozinhos |
| **Inventário** | Nasce da coleta, não é um segundo sistema |

O último ponto é subestimado. Em auditoria, "quantos hosts existem e o que roda neles" é pergunta frequente, e no Prometheus ela não tem dono.

## Onde o Prometheus ganha, e por margem larga

Métrica de aplicação. Latência por rota, taxa de erro por versão, saturação por pod. O modelo dimensional faz corte por label ser trivial, e o Zabbix não tem resposta boa para isso — item por host não é a mesma coisa que série temporal com cardinalidade.

Alerta baseado em SLO também. Consulta de taxa sobre janela, *burn rate* de orçamento de erro, recording rule — tudo isso o PromQL faz e o Zabbix faz mal.

## O que eu realmente faço

Os dois, com fronteira declarada.

```text
Zabbix       →  infraestrutura: host, rede, appliance, banco, certificado
Prometheus   →  aplicação: latência, erro, saturação, SLO
Grafana      →  painel único, as duas fontes lado a lado
Alertmanager →  rota única de alerta, independente da origem
```

A fronteira importa mais que a escolha. O erro que vejo com frequência não é usar a ferramenta errada — é usar as duas **sem combinar quem cobre o quê**, e descobrir no incidente que ninguém cobria o disco do nó.

## O custo escondido do template próprio

A parte que ninguém menciona quando recomenda Zabbix: template de fábrica cobre o genérico. O específico você escreve.

Já desenvolvi template para coisas que não tinham nenhum pronto, e o trabalho não é na coleta — é em decidir **o que é sinal**. Um stream de vídeo tem métricas que só fazem sentido no contexto dele, e nenhum template genérico vai saber que bitrate caindo por três intervalos seguidos importa mais que CPU a 80%.

Esse trabalho não desaparece ao trocar de ferramenta. Ele só muda de sintaxe.

## O resumo

Zabbix não é legado. É uma ferramenta de infraestrutura num mundo que passou a falar sobre aplicação.

Se a sua pergunta é "por que a latência subiu depois do deploy", Prometheus. Se é "o disco daquele storage vai encher no fim de semana", Zabbix. Se você tem as duas perguntas — e quase todo parque real tem — a resposta é as duas ferramentas, com a fronteira escrita em algum lugar que não seja a cabeça de uma pessoa só.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#zabbix</span>
    <span class="post-tag">#prometheus</span>
    <span class="post-tag">#monitoramento</span>
    <span class="post-tag">#multi-cloud</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; Todos os posts</a>
    <a href="../../../domains/monitoring/">Referência de Observabilidade &#8594;</a>
  </div>
</div>
