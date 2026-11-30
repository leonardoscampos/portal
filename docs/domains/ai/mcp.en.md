---
title: Model Context Protocol
description: The protocol standardizing how LLM clients discover and call tools — primitives, transport, request lifecycle and limits.
---

<div class="domain-page-hero" data-domain="ai">
  <div class="dph-left">
    <span class="dph-eyebrow">// ai-assisted-operations / mcp</span>
    <h1 class="dph-title">Model Context Protocol</h1>
    <p class="dph-desc">An open protocol for an LLM client to discover and call external tools. It solves transport and contract uniformly — and deliberately leaves out everything that is a product decision: which tools should exist, at what granularity, and what to return when a source fails.</p>
    <div class="dph-badges">
      <span class="tech-badge">MCP</span>
      <span class="tech-badge">JSON-RPC 2.0</span>
      <span class="tech-badge">SSE</span>
      <span class="tech-badge">stdio</span>
      <span class="tech-badge">FastMCP</span>
    </div>
  </div>
</div>

[← AI Overview](index.md) | [Agents &amp; Tools →](agents.md)

---

## The problem it solves

Before MCP, every integration between an LLM client and a tool was its own adapter. Thirty tools and four clients meant up to a hundred and twenty integrations.

MCP inverts that: the tool exposes a standardized surface, and any compatible client consumes it with no specific code.

| Without a protocol | With MCP |
|---|---|
| N×M integrations | The server speaks once, any client consumes |
| Manual discovery, documented elsewhere | Runtime discovery via `tools/list` |
| Implicit argument schema | JSON Schema declared per tool |
| Authentication reinvented per integration | Transport layer, uniform |

---

## Primitives

The protocol defines three capability types. In operations, almost everything that matters is a **tool**.

| Primitive | What it is | Who decides to use it |
|---|---|---|
| **Tool** | Executable function with an effect or data return | The model, while reasoning |
| **Resource** | URI-addressable content read as context | The client application |
| **Prompt** | Predefined interaction template | The user, explicitly |

!!! tip "In infrastructure, prefer tools"
    `resource` looks attractive for exposing "the deployment YAML", but cluster
    content is volatile and large. A tool that fetches on demand, filtered and
    scoped, spends less context and returns fresh data.

---

## Transport

=== "stdio"

    Child process, communication over standard input and output.

    ```json
    {
      "mcpServers": {
        "ops": { "command": "python", "args": ["-m", "ai.server"] }
      }
    }
    ```

    Simple and network-free. The server lives and dies with the client, and runs
    with the credentials of whoever started it — which is exactly what you do
    **not** want for a server that talks to production.

=== "SSE / HTTP"

    Long-running server, Server-Sent Events for the response channel.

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

    This is the model for operations: one deployment, its own identity, its own
    RBAC, auditable, serving several clients from the same instance.

---

## Lifecycle of a call

```text
client                           MCP server                target system
   │                                   │                        │
   ├── initialize ────────────────────►│                        │
   │◄── capabilities ──────────────────┤                        │
   ├── tools/list ────────────────────►│                        │
   │◄── [{name, description, schema}] ─┤                        │
   │                                   │                        │
   │  (model picks the tool)           │                        │
   ├── tools/call {name, arguments} ──►│                        │
   │                                   ├── kubectl / HTTP ─────►│
   │                                   │◄── data ───────────────┤
   │◄── content[] ─────────────────────┤                        │
```

Each tool's `description` **is prompt**. It is the text the model reads to decide whether that tool answers the question. A vague description produces the wrong call, and the cost shows up as model hallucination when the cause is in your schema.

---

## Declaring a tool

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
    """Search aggregated logs, which survive pod death.

    Use when the pod has already restarted or been replaced and
    `kubectl logs` no longer reaches the period of interest.
    """
    ...
```

Three things the schema carries that deserve attention:

- **Types and defaults** become client-side validation — `since: str = "1h"` keeps the model from inventing a format
- **The docstring** is the description exposed in `tools/list`
- **The docstring's second line** is where you say *when* to use it, and that is the information that most reduces wrong calls

---

## What MCP does not solve

| Out of scope | Whose job it is |
|---|---|
| Which tools exist and at what granularity | Your surface design |
| What to return when a source does not answer | Your error contract |
| Authorization per tool or per user | Your auth and RBAC layer |
| Idempotency of write operations | Your implementation |
| Cost and rate limits | Your infrastructure |

!!! danger "The protocol makes nothing secure"
    MCP standardizes the conversation, not authorization. An MCP server holding
    cluster-admin credentials is a cluster-admin reachable in natural language.
    Security is the subject of the [agent security](agent-security.md) page.

---

## When not to use it

- **Deterministic, repeated task** — a cron or CI job does it better, cheaper and without variability
- **The data already fits in context** — if the whole YAML fits, sending it directly is simpler than building a tool
- **Critical operation without human review** — a tool writing to production without approval trades speed for risk that rarely pays

---

## Next steps

- [Agents &amp; Tool Design](agents.md) — how to design the surface
- [Agent Security](agent-security.md) — authentication, RBAC and blast radius
- [Guide: MCP Applied to Operations](../../guides/mcp-para-operacao.md) — the architecture decisions collected
