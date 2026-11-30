---
title: "Tutorial: MCP Troubleshooting Server"
description: "Build a Python MCP server that exposes Kubernetes diagnostics to an agent — with authentication, least-privilege RBAC and in-cluster deployment."
---

# MCP Troubleshooting Server

By the end of this tutorial you will have an MCP server running on Kubernetes, exposing diagnostic tools to a client such as Claude, with bearer token authentication and read-only RBAC.

The architecture decisions behind these choices are in the [MCP applied to operations guide](../guides/mcp-para-operacao.md). This tutorial is the practical part.

!!! info "Prerequisites"
    - Python 3.12+
    - Access to a Kubernetes cluster with `kubectl` configured
    - Docker, for the container step
    - Optional: Prometheus and/or ArgoCD reachable from the cluster

---

## 1. Project skeleton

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
    ├── server.py          # entry point, registers the tools
    ├── config.py          # settings from environment variables
    ├── auth.py            # bearer token validation
    └── adapters/
        ├── http.py        # the only place that makes HTTP requests
        └── shell.py       # kubectl via subprocess
```

!!! tip "One exit point per protocol"
    Centralizing HTTP in `adapters/http.py` and subprocess in `adapters/shell.py`
    is what makes it possible to apply timeout, retry and deadline consistently
    later. Scattering `httpx.get()` across the code gets expensive at step 6.

---

## 2. Configuration and authentication

Authentication is not optional, and validation runs **at import** — so the server never starts misconfigured, including when launched straight through `uvicorn`.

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
                    "MCP_AUTH_TOKEN missing or too short (minimum 32 characters). "
                    "Generate with: openssl rand -hex 32"
                )

    settings = Settings()
    settings.validate()        # fails at import, not on the first request
    ```

=== "ai/auth.py"

    ```python
    import hmac
    from .config import settings

    def check_bearer(header: str | None) -> bool:
        if not header or not header.startswith("Bearer "):
            return False
        # constant time: prevents discovering the token by timing
        return hmac.compare_digest(header[7:], settings.auth_token)
    ```

!!! danger "Never log the token"
    Use `hmac.compare_digest`, never `==`. And do not include the header in an
    error message — that is the most common way to leak a credential into the log
    aggregator.

---

## 3. Your first tool

Name it after the **question**, not the technology. `debug_pod_crash`, not `kubectl_describe_pod`.

```python
# ai/server.py
from fastmcp import FastMCP
from .adapters.shell import kubectl

mcp = FastMCP("mcp-ops")

@mcp.tool()
async def debug_pod_crash(namespace: str, pod: str) -> dict:
    """Why is this pod restarting?

    Gathers describe, current logs, previous crash logs and events,
    already correlated.
    """
    describe = await kubectl("describe", "pod", pod, "-n", namespace)
    current  = await kubectl("logs", pod, "-n", namespace, "--tail=100")
    previous = await kubectl("logs", pod, "-n", namespace, "--previous", "--tail=100")
    events   = await kubectl("get", "events", "-n", namespace,
                             "--field-selector", f"involvedObject.name={pod}")

    return {
        "subject": pod,                 # signal scope — see step 6
        "describe": describe.output,
        "logs_current": current.output,
        "logs_previous": previous.output,
        "events": events.output,
        "complete": all(r.ok for r in (describe, current, events)),
        "blind_spots": [r.error for r in (describe, current, events) if not r.ok],
    }

app = mcp.sse_app()
```

!!! note "`--previous` is what cracks the case"
    The **previous** container's logs are the crash evidence. The pod running now
    usually holds nothing useful — it restarted clean.

---

## 4. The shell adapter, with a deadline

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
        return Result(ok=False, error=f"kubectl {args[0]}: timed out after {timeout}s")

    if proc.returncode != 0:
        return Result(ok=False, error=err.decode(errors="replace").strip())
    return Result(ok=True, output=out.decode(errors="replace"))
```

A `kubectl` call without a timeout hangs the whole process when the API server stops answering. Since tools query sources in parallel, one hang here holds up the entire report.

---

## 5. Running locally

```bash
export MCP_AUTH_TOKEN=$(openssl rand -hex 32)
export PROMETHEUS_URL=http://localhost:9090      # optional
uvicorn ai.server:app --reload --port 8000
```

Check that it started:

```bash
curl -s localhost:8000/healthz
```

If you forget the token, the server **does not start** — which is the intended behavior:

```text
RuntimeError: MCP_AUTH_TOKEN missing or too short (minimum 32 characters).
```

---

## 6. Tell transient failure from blind spot

Before moving to the cluster, get the error contract right. This is the part that pays off most in production.

```python
# ai/adapters/http.py
import asyncio, random, httpx
from .._time import monotonic          # time.monotonic
from ..config import settings

RETRIABLE = {429, 502, 503, 504}

async def fetch_json(url: str, *, mutation: bool = False, **kw) -> dict:
    deadline = monotonic() + settings.http_timeout_s
    delays = [] if mutation else [0.25, 0.75]      # mutations never retry

    for attempt, delay in enumerate([0, *delays]):
        if delay:
            await asyncio.sleep(delay * (0.8 + 0.4 * random.random()))   # jitter
        # only retry while there is still time budget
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
            break                       # a timeout is never retried
        except httpx.TransportError:
            continue

    raise RuntimeError(f"source unreachable: {url}")
```

| Rule | Reason |
|---|---|
| A timeout is never retried | Retrying would triple the report latency |
| Mutations never retry | A `503` may have been accepted — it would deploy twice |
| Retry only within the deadline | Retries must not blow the time budget |

The caller must turn the exception into an **explicit blind spot**, never into silence:

```python
"complete": False,
"blind_spots": ["prometheus: source unreachable"],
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

## 8. Least-privilege RBAC

Split it into separate roles. **Cluster-wide secret reads are equivalent to cluster-admin** — secrets hold ServiceAccount tokens and cloud credentials.

=== "General reads (ClusterRole)"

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
      # note: no "secrets" here
    ```

=== "Secrets (per-namespace Role)"

    ```yaml
    apiVersion: rbac.authorization.k8s.io/v1
    kind: Role
    metadata:
      name: mcp-ops-secrets-reader
      namespace: production      # bind ONLY where you will diagnose
    rules:
      - apiGroups: [""]
        resources: ["secrets"]
        verbs: ["get", "list"]
    ```

If you bind the secrets role in no namespace at all, the tools that depend on it return an **explicit** permission error — and every other tool keeps working. That is the correct degradation.

---

## 9. Deployment and probes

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

!!! warning "Probe endpoints carry no authentication"
    The kubelet sends no header. That is why `/healthz` and `/readyz` must be
    open — and **must not** expose cluster data or secret values. Return status
    only.

---

## 10. Connecting the client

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

Test it with a natural language question:

> "The pod `api-7d9f-xk2p` in namespace `production` keeps restarting. Why?"

The client should call `debug_pod_crash` and return describe, previous crash logs and correlated events — and, if a source fails, say so in `blind_spots` instead of omitting it.

---

## Next steps

- Add a `what_changed` tool correlating cluster events with deploys
- Expose `query_metrics` as an escape hatch for what the diagnosis does not cover
- Review the [design checklist](../guides/mcp-para-operacao.md#7-design-checklist) before pointing this at production
