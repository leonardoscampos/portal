---
title: Model Context Protocol
description: O protocolo que padroniza descoberta e chamada de ferramentas por clientes LLM — primitivas, transporte, ciclo de requisição e limites.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ia-operacao-assistida / mcp</span>
    <h1 class="dph-title">Model Context Protocol</h1>
    <p class="dph-desc">Um protocolo aberto para um cliente LLM descobrir e chamar ferramentas externas. Resolve transporte e contrato de forma uniforme — e deixa de fora, de propósito, tudo que é decisão de produto: quais ferramentas existir, com que granularidade e o que devolver quando a fonte falha.</p>
    <div class="dph-badges">
      <span class="tech-badge">MCP</span>
      <span class="tech-badge">JSON-RPC 2.0</span>
      <span class="tech-badge">SSE</span>
      <span class="tech-badge">stdio</span>
      <span class="tech-badge">FastMCP</span>
    </div>
  </div>
</div>

[← Visão Geral de IA](index.md) | [Agents &amp; Tools →](agents.md)

---

## O problema que ele resolve

Antes do MCP, cada integração entre um cliente LLM e uma ferramenta era um adaptador próprio. Trinta ferramentas e quatro clientes davam até cento e vinte integrações.

O MCP inverte isso: a ferramenta expõe uma superfície padronizada, e qualquer cliente compatível a consome sem código específico.

| Sem protocolo | Com MCP |
|---|---|
| Integração N×M | Servidor fala uma vez, qualquer cliente consome |
| Descoberta manual, documentada fora | Descoberta em runtime via `tools/list` |
| Schema de argumentos implícito | JSON Schema declarado por tool |
| Autenticação reinventada por integração | Camada de transporte, uniforme |

---

## Primitivas

O protocolo define três tipos de capacidade. Em operação, quase tudo que importa é **tool**.

| Primitiva | O que é | Quem decide usar |
|---|---|---|
| **Tool** | Função executável com efeito ou retorno de dado | O modelo, durante o raciocínio |
| **Resource** | Conteúdo endereçável por URI, lido como contexto | A aplicação cliente |
| **Prompt** | Template de interação pré-definido | O usuário, explicitamente |

!!! tip "Em infraestrutura, prefira tool"
    `resource` parece atraente para expor "o YAML do deployment", mas conteúdo de
    cluster é volátil e grande. Uma tool que busca sob demanda, com filtro e
    recorte, gasta menos contexto e devolve dado fresco.

---

## Transporte

=== "stdio"

    Processo filho, comunicação por entrada e saída padrão.

    ```json
    {
      "mcpServers": {
        "ops": { "command": "python", "args": ["-m", "ai.server"] }
      }
    }
    ```

    Simples e sem rede. O servidor vive e morre com o cliente, e roda com as
    credenciais de quem o iniciou — o que é exatamente o que você **não** quer
    para um servidor que fala com produção.

=== "SSE / HTTP"

    Servidor de longa duração, Server-Sent Events para o canal de resposta.

    ```json
    {
      "mcpServers": {
        "ops": {
          "type": "sse",
          "url": "https://mcp-ops.example.com/sse",
          "headers": { "Authorization": "Bearer <token>" }
        }
      }
    }
    ```

    É o modelo para operação: um deployment, identidade própria, RBAC próprio,
    auditável, e vários clientes atendidos pela mesma instância.

---

## Ciclo de uma chamada

```text
cliente                          servidor MCP              sistema alvo
   │                                   │                        │
   ├── initialize ────────────────────►│                        │
   │◄── capabilities ──────────────────┤                        │
   ├── tools/list ────────────────────►│                        │
   │◄── [{name, description, schema}] ─┤                        │
   │                                   │                        │
   │  (modelo escolhe a tool)          │                        │
   ├── tools/call {name, arguments} ──►│                        │
   │                                   ├── kubectl / HTTP ─────►│
   │                                   │◄── dado ───────────────┤
   │◄── content[] ─────────────────────┤                        │
```

O `description` de cada tool **é prompt**. É o texto que o modelo lê para decidir se aquela tool responde à pergunta. Uma descrição vaga gera chamada errada, e o custo aparece como alucinação do modelo quando a causa está no seu schema.

---

## Declarando uma tool

```python
from fastmcp import FastMCP

mcp = FastMCP("ops")

@mcp.tool()
async def search_logs(
    namespace: str,
    query: str,
    since: str = "1h",
    limit: int = 200,
) -> dict:
    """Busca em logs agregados, que sobrevivem à morte do pod.

    Use quando o pod já reiniciou ou foi substituído e `kubectl logs`
    não alcança mais o período de interesse.
    """
    ...
```

Três coisas que o schema carrega e valem atenção:

- **Tipos e defaults** viram validação no cliente — `since: str = "1h"` evita que o modelo invente um formato
- **A docstring** é a descrição exposta no `tools/list`
- **A segunda linha da docstring** é onde você diz *quando* usar, que é a informação que mais reduz chamada errada

---

## O que o MCP não resolve

| Fora do escopo | De quem é |
|---|---|
| Quais tools existir e em que granularidade | Projeto da sua superfície |
| O que devolver quando a fonte não responde | Seu contrato de erro |
| Autorização por tool ou por usuário | Sua camada de auth e RBAC |
| Idempotência de operação de escrita | Sua implementação |
| Limite de custo e de taxa | Sua infraestrutura |

!!! danger "O protocolo não torna nada seguro"
    MCP padroniza a conversa, não a autorização. Um servidor MCP com credencial
    de cluster-admin é um cluster-admin acessível por linguagem natural.
    Segurança é assunto da página de [segurança de agentes](agent-security.md).

---

## Quando não usar

- **Tarefa determinística e repetida** — um cron ou um job de CI resolve melhor, mais barato e sem variabilidade
- **O dado já cabe no contexto** — se o YAML inteiro cabe, mandar direto é mais simples que criar uma tool
- **Operação crítica sem revisão humana** — tool que escreve em produção sem aprovação troca velocidade por risco que raramente compensa

---

## Próximos passos

- [Agents &amp; Design de Tools](agents.md) — como desenhar a superfície
- [Segurança de Agentes](agent-security.md) — autenticação, RBAC e raio de alcance
- [Guia: MCP Aplicado a Operação](../../guides/mcp-para-operacao.md) — as decisões de arquitetura reunidas
