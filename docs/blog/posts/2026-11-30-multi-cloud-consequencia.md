---
date: 2026-11-30
authors:
  - leonardoscampos
categories:
  - Cloud
tags:
  - multi-cloud
  - arquitetura
  - consultoria
  - terraform
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="cloud">Cloud</span>
    <span class="post-read">30 nov 2026 · 6 min de leitura</span>
  </div>
  <h1 class="post-title">Multi-cloud não é estratégia, é consequência</h1>
  <p class="post-lead">Em oito anos desenhando arquitetura para clientes em AWS, Azure, GCP e Huawei, nunca vi uma empresa escolher multi-cloud. Vi empresas acordarem multi-cloud.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infraestrutura · DevOps · SRE</span>
  </div>
</div>

A apresentação de slide diz "estratégia multi-cloud para evitar aprisionamento de fornecedor". A realidade quase sempre é mais simples e menos nobre.

<!-- more -->

## Como as empresas chegam lá

| Caminho | O que aconteceu |
|---|---|
| **Aquisição** | Compraram uma empresa que rodava em outro provedor |
| **Crédito** | Um provedor ofereceu crédito grande e um time aceitou |
| **Time autônomo** | Engenharia de dados escolheu sozinha, e ninguém perguntou |
| **Exigência de cliente** | Um contrato grande pediu soberania ou região específica |
| **Produto SaaS** | O fornecedor que você usa só existe num provedor |

Nenhum desses é decisão de arquitetura. São fatos consumados que viram problema de arquitetura **depois**.

Isso muda o que você deve fazer a respeito.

## O erro: abstrair para o menor denominador

A reação instintiva é construir uma camada que esconde o provedor. Módulos genéricos, nomes neutros, nada específico vazando.

O resultado é previsível: você perde o que cada provedor faz de melhor e ganha uma camada que ninguém entende. Não dá para usar Spot do jeito que a AWS faz, nem o modelo de identidade do GCP, nem Arc no Azure — porque a abstração não tem lugar para isso.

E a camada vira o ativo mais frágil que você tem: código que não é produto, que ninguém de fora sabe manter, e que quebra a cada major do provedor.

## O que funciona: padronizar o processo, não o recurso

A fronteira que vale é mais acima.

```text
igual em todos os provedores
  ├─ como se pede infraestrutura        (pull request)
  ├─ como se aprova                     (gate de CI)
  ├─ como se nomeia e etiqueta          (convenção escrita)
  ├─ como se mede custo                 (tag obrigatória)
  └─ como se descobre que quebrou       (alerta num só lugar)

específico de cada provedor
  └─ o recurso em si, com tudo que ele tem de bom
```

Terraform ajuda aqui, mas não do jeito que costumam vender. O ganho não é "o mesmo código roda em qualquer nuvem" — isso raramente acontece e quando acontece é ruim. O ganho é **o mesmo fluxo de trabalho**: plan no PR, apply controlado, state remoto, revisão por código. O HCL é diferente para cada provedor, e tudo bem.

## O custo que ninguém coloca na conta

Multi-cloud não dobra o trabalho. Multiplica por algo entre dois e três, e o excedente está em lugares pouco óbvios:

- **Rede.** Conectar duas nuvens é projeto próprio, com custo de egresso que aparece na fatura do mês seguinte.
- **Identidade.** Federar acesso entre provedores é onde os furos de segurança moram.
- **Expertise.** Um bom engenheiro de AWS não é automaticamente um bom engenheiro de Azure, e fingir que é custa caro.
- **Plantão.** Quem é acordado às três da manhã precisa saber operar os dois.

O terceiro é o que mais subestimam. Profundidade real em dois provedores é raro; o comum é um time ótimo num e mediano no outro — e o mediano é onde o incidente acontece.

## A pergunta que eu faço primeiro

Antes de desenhar qualquer coisa, uma só: **qual carga roda onde, e por quê?**

Se a resposta tiver "por causa de um crédito que vence ano que vem", a arquitetura certa talvez seja planejar a saída, não a convivência. Se tiver "porque o cliente exige região local", então é permanente e vale investir na fronteira.

Multi-cloud por acidente que ninguém assumiu é a pior configuração possível: você paga o custo da complexidade sem nunca ter decidido pagá-lo.

## O resumo

Trate multi-cloud como o que normalmente é — consequência de decisões tomadas em outro lugar, por outras razões — e você vai desenhar a coisa certa: processo uniforme, recurso nativo, fronteira explícita e uma decisão consciente sobre o que é permanente e o que é dívida a quitar.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#multi-cloud</span>
    <span class="post-tag">#arquitetura</span>
    <span class="post-tag">#consultoria</span>
    <span class="post-tag">#terraform</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; Todos os posts</a>
    <a href="../../../domains/cloud/">Referência de Cloud &#8594;</a>
  </div>
</div>
