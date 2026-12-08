# Enterprise Core Integration Guide

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-25

## Overview

ORPRA.AI Enterprise Core is an external RAG (Retrieval-Augmented Generation) service that
provides document ingestion, search, and evidence retrieval. dibaso-core integrates with it
through a typed client and contract-based boundary.

## Architecture

```
 App (core_api, agent_api, mcp_server)
   │
   ▼
 EnterpriseCoreClient  ──→  Enterprise Core (or mock on port 8055)
   │
   uses
   │
   ▼
 dibaso_enterprise_core_contracts (Pydantic DTOs)
```

## Contracts Package

`libs/dibaso_enterprise_core_contracts` defines:

- `SearchRequest`, `SearchResponse`, `SearchResult`
- `DocumentIngestRequest`, `DocumentIngestResponse`
- `EvidenceResponse`, `EvidenceItem`
- `CapabilitySet`, `CapabilityName` (enum: search, ingest, evidence, semantic_search)
- `HealthResponse`, `ServiceVersion`
- Error types: `EnterpriseCoreBoundaryError`, `ServiceUnavailableError`, `CapabilityDeniedError`, `EnterpriseCoreTimeoutError`, `EnterpriseCoreConnectionError`

## Client API

```python
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig

config = EnterpriseCoreConfig.from_env()
client = EnterpriseCoreClient(config)

# Health check
health = await client.health()

# Search
from dibaso_enterprise_core_contracts import SearchRequest
results = await client.search(SearchRequest(query="invoice overdue"))

# Document ingestion
from dibaso_enterprise_core_contracts import DocumentIngestRequest
result = await client.ingest(DocumentIngestRequest(title="Q4 Report", content="..."))

# Evidence retrieval
evidence = await client.evidence("doc-001")

# Full capability probe (health + capabilities + latency)
probe = await client.probe()
```

## Configuration

All configuration is via environment variables with `DIBASO_ENTERPRISE_CORE_` prefix:

| Variable | Default | Description |
|----------|---------|-------------|
| `DIBASO_ENTERPRISE_CORE_ENABLED` | `true` | Enable/disable the integration |
| `DIBASO_ENTERPRISE_CORE_BASE_URL` | `http://localhost:8055` | Service URL |
| `DIBASO_ENTERPRISE_CORE_TIMEOUT_SECONDS` | `10` | Request timeout |
| `DIBASO_ENTERPRISE_CORE_CIRCUIT_THRESHOLD` | `3` | Circuit breaker threshold |
| `DIBASO_ENTERPRISE_CORE_CIRCUIT_OPEN_SECONDS` | `30` | Circuit open duration |

## Error Handling

The client raises typed exceptions from the contracts package; each `code` is an `AppError` code:

| Upstream result | Exception | `code` |
|-----------------|-----------|--------|
| 403 | `CapabilityDeniedError` | `EC_CAPABILITY_DENIED` |
| 404 | `EnterpriseCoreBoundaryError` | `NOT_FOUND` |
| other 4xx/5xx, open circuit | `ServiceUnavailableError` | `EC_SERVICE_UNAVAILABLE` |
| timeout | `EnterpriseCoreTimeoutError` | `EC_TIMEOUT` |
| connection refused | `EnterpriseCoreConnectionError` | `EC_CONNECTION_ERROR` |

The client does not retry; callers decide based on `retryable`.

```python
from dibaso_enterprise_core_contracts import (
    ServiceUnavailableError,
    CapabilityDeniedError,
    EnterpriseCoreTimeoutError,
)

try:
    results = await client.search(request)
except ServiceUnavailableError:
    # Service is down — degrade gracefully
    ...
except EnterpriseCoreTimeoutError:
    # Request timed out — may retry
    ...
```

## Graceful Degradation

Each app registers the Enterprise Core service at startup:

```python
from dibaso_common.service_availability import ServiceRegistry, ServiceDescriptor

registry = ServiceRegistry.instance()
registry.register(ServiceDescriptor(
    service_id="enterprise_core",
    health_url=f"{config.base_url}/health",
    capabilities_url=f"{config.base_url}/v1/capabilities",
), enabled=config.enabled)
```

Routes that depend on Enterprise Core should check availability:

```python
from dibaso_common.service_availability import require_service

@app.get("/v1/enterprise-search")
@require_service("enterprise_core")
async def search(...):
    return await client.search(request)
```

## Mock Service

`apps/mocks/enterprise_core_mock` runs on port 8055 and provides:

- All contract endpoints with deterministic seed data
- Error simulation via `X-Mock-Error-Mode` header (timeout, unavailable, capability_denied)
- Docker Compose `with-mocks` profile

## Gateway (Optional)

`apps/enterprise_core_gateway` is an optional infrastructure-layer proxy. Deploy it when you need:

- Centralized audit logging
- Rate-limiting or access control
- Protocol translation for upstream API changes

Most deployments should skip the gateway and let apps call Enterprise Core directly.

## Observability

The client emits:
- Trace spans: `enterprise_core.<operation>` with method, path, status attributes
- Correlation headers: `x-request-id` and `traceparent` propagated to upstream
- Circuit breaker state changes logged as structured events
