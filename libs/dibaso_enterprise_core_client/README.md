# dibaso_enterprise_core_client

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Canonical typed client for the **Enterprise Core** external service boundary. Applications
use this client directly to communicate with the Enterprise Core RAG service — the
`DIBASO_ENTERPRISE_CORE_BASE_URL` environment variable determines the target (real service,
mock, or gateway).

## Classification

| Field | Value |
|-------|-------|
| `implementation_scope` | `public_client` |
| `implementation_status` | `implemented_in_repo` |

## Routing model

Apps import `EnterpriseCoreClient` and call it directly. The base URL of the target service
is configured per-environment:

| Scenario | `DIBASO_ENTERPRISE_CORE_BASE_URL` |
|----------|----------------------------------|
| Local dev with mock | `http://enterprise-core-mock:8055` |
| Local dev with gateway | `http://enterprise-core-gateway:8040` |
| Production (direct) | `https://enterprise-core.example.com` |
| Production (via gateway) | `http://enterprise-core-gateway:8040` |

The gateway is **optional infrastructure** — there is no code-level difference between
direct and gateway-routed access.

## Resilience

The client reuses primitives from `dibaso_ai_runtime`:
- `RetryPolicy` — configurable retry with exponential backoff and jitter
- `CircuitBreakerRegistry` — circuit breaker per operation
- `Deadline` — deadline budget propagation

## Usage

```python
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig

config = EnterpriseCoreConfig()  # reads from DIBASO_ENTERPRISE_CORE_* env vars
client = EnterpriseCoreClient(config)

# Health check
health = await client.health()

# Search
from dibaso_enterprise_core_contracts import SearchRequest
results = await client.search(SearchRequest(query="invoice overdue"))

# Document ingestion
from dibaso_enterprise_core_contracts import DocumentIngestRequest
result = await client.ingest(DocumentIngestRequest(title="Q4 Report", content="..."))
```

## Related docs

- `libs/dibaso_enterprise_core_contracts/README.md` — contracts consumed by this client
- `apps/enterprise_core_gateway/README.md` — optional gateway facade
- `apps/mocks/enterprise_core_mock/README.md` — contract-compliant mock service

## Related

- `libs/dibaso_enterprise_core_contracts` — the typed contracts this client uses
- `apps/enterprise_core_gateway` — optional gateway facade
- `apps/mocks/enterprise_core_mock` — contract-compliant mock for dev/test
