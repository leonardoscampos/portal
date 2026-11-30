---
title: "Tutorial: Servidor MCP para Troubleshooting"
description: "Construa um servidor MCP em Python que expõe diagnóstico de Kubernetes a um agente — com autenticação, RBAC de menor privilégio e deploy em cluster."
---

# Servidor MCP para Troubleshooting

Ao final deste tutorial você terá um servidor MCP rodando em Kubernetes, expondo tools de diagnóstico a um cliente como o Claude, com autenticação por bearer token e RBAC somente leitura.

As decisões de arquitetura por trás das escolhas aqui estão no [guia de MCP aplicado a operação](../guides/mcp-para-operacao.md). Este tutorial é a parte prática.

!!! info "Pré-requisitos"
    - Python 3.12+
    - Acesso a um cluster Kubernetes e `kubectl` configurado
    - Docker, para a etapa de container
    - Opcional: Prometheus e/ou ArgoCD acessíveis a partir do cluster

---

## 1. Esqueleto do projeto

```bash
mkdir mcp-ops && cd mcp-ops
python -m venv .venv && source .venv/bin/activate
pip install "fastmcp>=4,<5" httpx uvicorn
```

```text
mcp-ops/
├── pyproject.toml
├── Dockerfile
└── ai/
    ├── server.py          # entry point, registra as tools
    ├── config.py          # settings via variáveis de ambiente
    ├── auth.py            # validação do bearer token
    └── adapters/
        ├── http.py        # o único lugar que faz requisição HTTP
        └── shell.py       # kubectl via subprocess
```

!!! tip "Um único ponto de saída por protocolo"
    Centralizar HTTP em `adapters/http.py` e subprocess em `adapters/shell.py`
    é o que torna possível aplicar timeout, retry e deadline de forma
    consistente depois. Espalhar `httpx.get()` pelo código custa caro no passo 6.

---

## 2. Configuração e autenticação

A autenticação não é opcional, e a validação roda **no import** — assim o servidor não sobe mal configurado, inclusive quando iniciado direto pelo `uvicorn`.

=== "ai/config.py"

    ```python
    import os
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class Settings:
        auth_token: str = os.getenv("MCP_AUTH_TOKEN", "")
        allow_mutations: bool = os.getenv("MCP_ALLOW_MUTATIONS", "false") == "true"
        prometheus_url: str | None = os.getenv("PROMETHEUS_URL")
        http_timeout_s: float = float(os.getenv("MCP_HTTP_TIMEOUT", "10"))

        def validate(self) -> None:
            if len(self.auth_token) < 32:
                raise RuntimeError(
                    "MCP_AUTH_TOKEN ausente ou curto demais (mínimo 32 caracteres). "
                    "Gere com: openssl rand -hex 32"
                )

    settings = Settings()
    settings.validate()        # falha no import, não na primeira requisição
    ```

=== "ai/auth.py"

    ```python
    import hmac
    from .config import settings

    def check_bearer(header: str | None) -> bool:
        if not header or not header.startswith("Bearer "):
            return False
        # tempo constante: evita descobrir o token por timing
        return hmac.compare_digest(header[7:], settings.auth_token)
    ```

!!! danger "Nunca registre o token em log"
    Use `hmac.compare_digest`, nunca `==`. E não inclua o header em mensagem de
    erro — é o jeito mais comum de vazar credencial para o agregador de logs.

---

## 3. A primeira tool

Nomeie pela **pergunta**, não pela tecnologia. `debug_pod_crash`, não `kubectl_describe_pod`.

```python
# ai/server.py
from fastmcp import FastMCP
from .adapters.shell import kubectl

mcp = FastMCP("mcp-ops")

@mcp.tool()
async def debug_pod_crash(namespace: str, pod: str) -> dict:
    """Por que este pod está reiniciando?

    Reúne describe, logs atuais, logs do crash anterior e eventos,
    já correlacionados.
    """
    describe = await kubectl("describe", "pod", pod, "-n", namespace)
    current  = await kubectl("logs", pod, "-n", namespace, "--tail=100")
    previous = await kubectl("logs", pod, "-n", namespace, "--previous", "--tail=100")
    events   = await kubectl("get", "events", "-n", namespace,
                             "--field-selector", f"involvedObject.name={pod}")

    return {
        "subject": pod,                 # escopo do sinal — ver passo 6
        "describe": describe.output,
        "logs_current": current.output,
        "logs_previous": previous.output,
        "events": events.output,
        "complete": all(r.ok for r in (describe, current, events)),
        "blind_spots": [r.error for r in (describe, current, events) if not r.ok],
    }

app = mcp.sse_app()
```

!!! note "`--previous` é o que resolve o caso"
    Os logs do container **anterior** são a evidência do crash. O pod que está no
    ar agora costuma não ter nada de útil — foi reiniciado limpo.

---

## 4. O adapter de shell, com deadline

```python
# ai/adapters/shell.py
import asyncio
from dataclasses import dataclass

@dataclass
class Result:
    ok: bool
    output: str = ""
    error: str = ""

async def kubectl(*args: str, timeout: float = 15.0) -> Result:
    try:
        proc = await asyncio.create_subprocess_exec(
            "kubectl", *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        out, err = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        return Result(ok=False, error=f"kubectl {args[0]}: timeout após {timeout}s")

    if proc.returncode != 0:
        return Result(ok=False, error=err.decode(errors="replace").strip())
    return Result(ok=True, output=out.decode(errors="replace"))
```

Um `kubectl` sem timeout trava o processo inteiro quando o API server não responde. Como as tools consultam fontes em paralelo, um hang aqui segura o relatório todo.

---

## 5. Rodando local

```bash
export MCP_AUTH_TOKEN=$(openssl rand -hex 32)
export PROMETHEUS_URL=http://localhost:9090      # opcional
uvicorn ai.server:app --reload --port 8000
```

Confira que subiu:

```bash
curl -s localhost:8000/healthz
```

Se você esquecer o token, o servidor **não sobe** — é o comportamento desejado:

```text
RuntimeError: MCP_AUTH_TOKEN ausente ou curto demais (mínimo 32 caracteres).
```

---

## 6. Distinga falha transitória de ponto cego

Antes de ir para o cluster, acerte o contrato de erro. Esta é a parte que mais se paga em produção.

```python
# ai/adapters/http.py
import asyncio, random, httpx
from .._time import monotonic          # time.monotonic
from ..config import settings

RETRIABLE = {429, 502, 503, 504}

async def fetch_json(url: str, *, mutation: bool = False, **kw) -> dict:
    deadline = monotonic() + settings.http_timeout_s
    delays = [] if mutation else [0.25, 0.75]      # mutação nunca repete

    for attempt, delay in enumerate([0, *delays]):
        if delay:
            await asyncio.sleep(delay * (0.8 + 0.4 * random.random()))   # jitter
        # só repete se ainda houver orçamento de tempo
        if monotonic() >= deadline:
            break
        try:
            async with httpx.AsyncClient(timeout=settings.http_timeout_s) as c:
                r = await c.get(url, **kw)
            if r.status_code in RETRIABLE and not mutation:
                continue
            r.raise_for_status()
            return r.json()
        except httpx.TimeoutException:
            break                       # timeout nunca repete
        except httpx.TransportError:
            continue

    raise RuntimeError(f"fonte inacessível: {url}")
```

| Regra | Motivo |
|---|---|
| Timeout nunca repete | Repetir triplicaria a latência do relatório |
| Mutação nunca repete | Um `503` pode ter sido aceito — aplicaria o deploy duas vezes |
| Só repete dentro do deadline | Retry não pode desfazer o orçamento de tempo |

Quem chama deve transformar a exceção em **ponto cego explícito**, nunca em silêncio:

```python
"complete": False,
"blind_spots": ["prometheus: fonte inacessível"],
```

---

## 7. Container

```dockerfile
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && curl -LO "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl" \
 && install -m 0755 kubectl /usr/local/bin/kubectl && rm kubectl \
 && apt-get purge -y curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml .
RUN pip install --no-cache-dir .

COPY ai/ ./ai/
RUN useradd -u 10001 -m app
USER 10001

EXPOSE 8000
CMD ["uvicorn", "ai.server:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t mcp-ops .
docker run -p 8000:8000 -e MCP_AUTH_TOKEN="$(openssl rand -hex 32)" mcp-ops
```

---

## 8. RBAC de menor privilégio

Divida em papéis separados. **Leitura de secrets cluster-wide equivale a cluster-admin** — secrets contêm tokens de ServiceAccount e credenciais de cloud.

=== "Leitura geral (ClusterRole)"

    ```yaml
    apiVersion: rbac.authorization.k8s.io/v1
    kind: ClusterRole
    metadata:
      name: mcp-ops-reader
    rules:
      - apiGroups: [""]
        resources: ["pods", "pods/log", "events", "services"]
        verbs: ["get", "list"]
      - apiGroups: ["apps"]
        resources: ["deployments", "replicasets"]
        verbs: ["get", "list"]
      # repare: nenhum "secrets" aqui
    ```

=== "Secrets (Role por namespace)"

    ```yaml
    apiVersion: rbac.authorization.k8s.io/v1
    kind: Role
    metadata:
      name: mcp-ops-secrets-reader
      namespace: producao        # vincule SÓ onde for diagnosticar
    rules:
      - apiGroups: [""]
        resources: ["secrets"]
        verbs: ["get", "list"]
    ```

Se você não vincular o papel de secrets em namespace nenhum, as tools que dependem disso retornam erro de permissão **explícito** — e todas as outras seguem funcionando. É a degradação correta.

---

## 9. Deploy e probes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mcp-ops
  namespace: mcp-ops
spec:
  replicas: 1
  selector: { matchLabels: { app: mcp-ops } }
  template:
    metadata: { labels: { app: mcp-ops } }
    spec:
      serviceAccountName: mcp-ops
      securityContext:
        runAsNonRoot: true
        seccompProfile: { type: RuntimeDefault }
      containers:
        - name: mcp-ops
          image: registry.example.com/mcp-ops:1.0.0
          securityContext:
            readOnlyRootFilesystem: true
            allowPrivilegeEscalation: false
            capabilities: { drop: ["ALL"] }
          envFrom:
            - secretRef: { name: mcp-ops }
          livenessProbe:
            httpGet: { path: /healthz, port: 8000 }
          readinessProbe:
            httpGet: { path: /readyz, port: 8000 }
```

```bash
kubectl create namespace mcp-ops
kubectl -n mcp-ops create secret generic mcp-ops \
  --from-literal=MCP_AUTH_TOKEN="$(openssl rand -hex 32)"
kubectl apply -f deployment.yaml
```

!!! warning "Os endpoints de probe não levam autenticação"
    O kubelet não envia header. Por isso `/healthz` e `/readyz` precisam ser
    abertos — e **não podem** expor dado de cluster nem valor de secret.
    Devolva apenas status.

---

## 10. Conectando o cliente

```json
{
  "mcpServers": {
    "ops": {
      "type": "sse",
      "url": "https://mcp-ops.example.com/sse",
      "headers": { "Authorization": "Bearer <MCP_AUTH_TOKEN>" }
    }
  }
}
```

Teste com uma pergunta em linguagem natural:

> "O pod `api-7d9f-xk2p` no namespace `producao` está reiniciando. Por quê?"

O cliente deve chamar `debug_pod_crash` e devolver describe, logs do crash anterior e eventos correlacionados — e, se alguma fonte falhar, dizer isso em `blind_spots` em vez de omitir.

---

## Próximos passos

- Adicione uma tool `what_changed` cruzando eventos do cluster com deploys
- Exponha `query_metrics` como escape hatch para o que o diagnóstico não cobre
- Revise o [checklist de projeto](../guides/mcp-para-operacao.md#7-checklist-de-projeto) antes de apontar isso para produção
