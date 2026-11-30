---
date: 2026-11-21
authors:
  - leonardoscampos
categories:
  - Platform
tags:
  - platform-engineering
  - observabilidade
  - maturidade
  - slo
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="platform">Platform Engineering</span>
    <span class="post-read">21 nov 2026 · 7 min de leitura</span>
  </div>
  <h1 class="post-title">Medir antes de mandar</h1>
  <p class="post-lead">"Todo serviço precisa ter SLO" numa página de wiki não produz um SLO sequer. Construí uma plataforma que, em vez de exigir o padrão, mede a distância até ele — e o número faz o trabalho que o comunicado não fez.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infraestrutura · DevOps · SRE</span>
  </div>
</div>

Todo time de plataforma passa por isso. Alguém escreve o padrão de observabilidade, publica numa wiki, anuncia no canal. Seis meses depois metade dos serviços continua sem alerta, e ninguém sabe exatamente qual metade.

O problema não é o padrão estar errado. É que **mandato sem medição é opinião**.

<!-- more -->

## Por que o comunicado não funciona

Três razões, todas previsíveis:

- **Ninguém sabe onde está.** Um time não consegue responder "quantos dos meus serviços cumprem o padrão?" sem auditar à mão.
- **Não há direção.** "Não cumpre" é binário e desanimador. Um time a 80% do caminho recebe o mesmo vermelho de um que nem começou.
- **O padrão envelhece em silêncio.** A wiki diz uma coisa, a realidade virou outra, e a distância entre as duas não aparece em lugar nenhum.

A conclusão que cheguei: o trabalho da plataforma não é exigir conformidade. É **tornar a lacuna visível** e deixar que ela incomode.

## O desenho

Construí o **SRE Center** em cima de quatro peças:

```text
baselines YAML   →  o padrão, versionado e revisado como código
adapters         →  leem o estado real de cada provedor
detector         →  compara estado contra baseline
scorer           →  0–100 e nível de maturidade L1–L5
```

A ordem importa. Nada disso pergunta nada a ninguém.

## A baseline é código, e é somente leitura

O padrão vive num YAML por tecnologia — `kubernetes.yaml`, `postgres.yaml`, `kafka.yaml`. Revisado por pull request, como qualquer outra coisa que importa.

Uma regra que me pareceu pedante no começo e provou valor depois: **a API nunca escreve na baseline.** Ela é fonte de verdade somente leitura. Se o padrão muda, muda num PR que alguém revisa — nunca por um endpoint que alguém chamou numa terça-feira.

Sem isso, "o padrão" vira o que a última pessoa configurou na interface, e você voltou à wiki, só que pior.

O efeito colateral bom: adicionar uma tecnologia é criar um YAML. O carregador descobre sozinho pelo nome do arquivo; nenhum código muda.

## Detectar, não perguntar

O segundo princípio é o que separa plataforma de planilha: **nenhum time preenche formulário**.

Os adapters leem o estado real de Datadog, Prometheus, OpenTelemetry, AWS, GCP e Azure. Se um serviço tem alerta configurado, a plataforma sabe porque foi olhar — não porque alguém marcou uma caixa.

Isso tem uma consequência prática que eu subestimei: **o dado nunca fica velho**. Planilha de conformidade está desatualizada no dia seguinte ao preenchimento. Varredura contínua não tem esse problema.

E força multi-provedor desde o primeiro dia. O time A usa Datadog, o time B usa Prometheus, e nenhum dos dois vai migrar porque a plataforma preferiria. Ou ela encontra os dois onde estão, ou cobre metade da empresa.

## L1 a L5, não aprovado/reprovado

A escolha que mais mudou a recepção: o resultado não é booleano.

| | |
|---|---|
| **Binário** | "não conforme" — igual para quem está a 10% e a 90% |
| **Maturidade** | "L3" — você está aqui, o próximo passo é esse |

Um número com direção transforma a conversa. "Subir de L2 para L3 exige alerta de saturação nestes seis recursos" é uma tarefa. "Não conforme" é uma bronca.

E o score agrega: por recurso, por time, por domínio. Um gestor vê onde investir sem precisar entender Prometheus; um engenheiro vê exatamente o que falta no serviço dele.

## O que eu faria diferente

**Começaria com menos tecnologias.** A tentação é cobrir tudo — Kubernetes, EC2, ASG, Postgres, MySQL, Redis, Kafka, RabbitMQ. Teria sido melhor acertar duas e expandir, porque cada baseline nova é uma conversa sobre o que conta como "bom" naquela tecnologia, e essa conversa é mais lenta que o código.

**Mediria a adoção da própria plataforma.** Irônico: construí algo para medir maturidade e não instrumentei quem olha, com que frequência e se o score sobe depois. Plataforma sem telemetria de uso é exatamente o erro que ela existe para apontar.

## O resumo

Plataforma interna não ganha por autoridade. Ganha por tornar visível uma coisa que o time já queria saber e não tinha como descobrir.

Se o seu padrão de observabilidade vive numa wiki, você não tem padrão — tem uma intenção. O padrão começa a existir no dia em que alguém consegue abrir uma tela e ver quanto falta.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#platform-engineering</span>
    <span class="post-tag">#observabilidade</span>
    <span class="post-tag">#maturidade</span>
    <span class="post-tag">#slo</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; Todos os posts</a>
    <a href="../../../domains/monitoring/">Referência de Observabilidade &#8594;</a>
  </div>
</div>
