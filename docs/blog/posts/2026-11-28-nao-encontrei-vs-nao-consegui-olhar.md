---
date: 2026-11-28
authors:
  - leonardoscampos
categories:
  - Security
tags:
  - devsecops
  - vulnerabilidades
  - rbac
  - auditoria
---

<div class="post-header">
  <div class="post-meta">
    <span class="post-cat" data-c="security">Segurança</span>
    <span class="post-read">28 nov 2026 · 7 min de leitura</span>
  </div>
  <h1 class="post-title">"Não encontrei" e "não consegui olhar" não são a mesma coisa</h1>
  <p class="post-lead">É a falha mais comum que vejo em pipeline de segurança, e a mais perigosa: uma varredura que não conseguiu ler o alvo reporta exatamente igual a uma que leu e não achou nada.</p>
  <div class="post-author">
    <img src="../../../assets/avatar.png" alt="Leonardo Campos">
    <span><b>Leonardo Campos</b>Infraestrutura · DevOps · SRE</span>
  </div>
</div>

Um scanner devolve zero achados. O pipeline fica verde. O time segue em frente.

A pergunta que quase ninguém faz: **zero achados porque está limpo, ou zero achados porque o scanner não enxergou nada?**

<!-- more -->

## As três respostas que viram uma só

Toda ferramenta de auditoria opera sobre três estados possíveis, e a maioria colapsa todos em "ok":

| Estado | Exemplo | O que significa |
|---|---|---|
| **Respondeu, vazio** | CRD não instalado, objeto inexistente | Legítimo. Não há o que achar. |
| **Não conseguiu perguntar** | `403 Forbidden`, token expirado, API fora | Desconhecido. Pode haver qualquer coisa. |
| **Respondeu em parte** | Lista visível, itens ilegíveis | Pior dos dois. Parece completo. |

O terceiro é o que mais escapa. "Gatekeeper está instalado e não há violations" é uma afirmação muito diferente de "Gatekeeper está instalado e eu não consegui ler as constraints" — e as duas saem no relatório como a mesma linha verde.

## Por que isso é pior em segurança que em qualquer outro lugar

Num diagnóstico de performance, relatório incompleto custa tempo: você investiga de novo.

Em segurança, relatório incompleto **afirma conformidade**. Alguém marca o item na planilha de auditoria, o release passa no gate, e a dívida vira invisível até alguém explorá-la.

> Um erro admite ignorância. Um falso "nada encontrado" afirma uma coisa que você não verificou.

A assimetria é brutal: o custo de um falso positivo é meia hora de investigação. O custo de um falso negativo é o incidente.

## Como isso acontece na prática

Os três jeitos mais comuns de chegar lá:

**Permissão insuficiente tratada como lista vazia.** O scanner roda com uma ServiceAccount que não lê certos namespaces. A API devolve `403`, a biblioteca cliente devolve lista vazia, o código itera sobre zero itens e conclui que está tudo bem.

**Timeout engolido no `try/except`.** A fonte demora, a exceção é capturada "para não quebrar o pipeline", e a ausência de dado vira ausência de problema.

**Ferramenta ausente.** O passo chama `trivy`, o binário não está na imagem, o comando falha, e um `|| true` no script salva o pipeline de ficar vermelho. Eu já vi esse exato `|| true` sobreviver meses.

Repare que **nenhum dos três é bug de lógica de segurança**. São decisões de engenharia tomadas para o pipeline não quebrar — e que transformam o pipeline numa ferramenta que nunca quebra e nunca avisa.

## O contrato que resolve

A saída de qualquer tool de auditoria precisa carregar três campos, não um:

```json
{
  "findings": [],
  "complete": false,
  "unreadable": [
    "rbac: 403 Forbidden ao listar ClusterRoleBindings",
    "gatekeeper: constraints ilegíveis no namespace prod"
  ],
  "summary": "AUDITORIA INCOMPLETA — 2 fontes não puderam ser lidas"
}
```

Três regras em cima disso:

1. **`findings` vazio com `complete: false` nunca é sucesso.** O gate do pipeline olha `complete`, não o tamanho da lista.
2. **O resumo muda de texto.** Quando há qualquer `unreadable`, ele abre com *auditoria incompleta* em vez de afirmar conformidade. Quem lê rápido lê o resumo.
3. **`unreadable` diz qual fonte e por quê.** "Falhou" não acionável; `403 em ClusterRoleBindings` manda alguém ajustar o RBAC.

## O caso de borda que mais engana

Leitura parcial. O scanner consegue listar os objetos mas não consegue ler o conteúdo de alguns.

Esse é o pior porque o relatório parece ter funcionado: tem dado, tem estrutura, tem contagem. A ausência está dentro dos itens, não no lugar deles.

A regra que eu aplico: **se qualquer item de um conjunto foi ilegível, o conjunto inteiro é incompleto.** Não existe "90% auditado" num gate — ou você verificou aquela dimensão, ou não verificou.

## Onde mais isso vale

Implementei esse contrato num servidor MCP de troubleshooting, onde o mesmo princípio aparece fora de segurança: fonte de observabilidade que não respondeu vira ponto cego explícito, e a causa raiz volta como `null` em vez da melhor hipótese disponível.

Mas é em segurança que ele deixa de ser boa prática e vira requisito. Relatório de vulnerabilidade sem distinção entre vazio e cego é pior que não ter relatório — porque não ter relatório pelo menos ninguém confunde com estar seguro.

## O teste de trinta segundos

Pegue o seu scanner favorito, remova a permissão de leitura de um namespace, e rode de novo.

Se o pipeline continuar verde, você não tem uma varredura. Tem um carimbo.

<div class="post-footer">
  <div class="post-tags">
    <span class="post-tag">#devsecops</span>
    <span class="post-tag">#vulnerabilidades</span>
    <span class="post-tag">#rbac</span>
    <span class="post-tag">#auditoria</span>
  </div>
  <div class="post-nav">
    <a href="../../">&#8592; Todos os posts</a>
    <a href="../../../domains/security/">Referência de Segurança &#8594;</a>
  </div>
</div>
