# enterprise_core_gateway

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`enterprise_core_gateway` is an **optional infrastructure-layer proxy/facade** for the
external **ORPRA.AI Enterprise Core** RAG service. It delegates all operations to
`EnterpriseCoreClient` — it does not implement any RAG logic itself.

## When to deploy the gateway

Most applications should import `EnterpriseCoreClient` directly from
`libs/dibaso_enterprise_core_client`. The gateway is only needed when:

- **Centralized audit logging** — a single ingress point for compliance
- **Rate-limiting / access control** — infrastructure-level throttling
- **Protocol translation** — if the upstream API surface changes and you want to shield apps

If none of these apply, skip the gateway and let apps call Enterprise Core directly
via `DIBASO_ENTERPRISE_CORE_BASE_URL`.

## Routing model

| Scenario | Config |
|----------|--------|
| Apps call Enterprise Core directly (default) | `DIBASO_ENTERPRISE_CORE_BASE_URL=http://enterprise-core-mock:8055` |
| Apps route through gateway | `DIBASO_ENTERPRISE_CORE_BASE_URL=http://enterprise-core-gateway:8040` |

There is no code-level difference — only the URL changes.

## Responsibilities
- Delegate all RAG operations to `EnterpriseCoreClient`
- Enforce tenant isolation via `SecurityContext`
- Expose observability baseline (health, metrics, tracing)
- Probe upstream health in its own `/health` response

## What this component does NOT own
- RAG algorithms, embedding models, or corpus storage
- Direct Enterprise Core API logic — all calls go through the typed client
- Proprietary ERP business rules

## Local usage
Run locally:
```bash
python -m enterprise_core_gateway.main
```

Build image:
```bash
docker build -f apps/enterprise_core_gateway/Dockerfile -t dibaso/enterprise-core-gateway:local .
```

## Key endpoints
- `/health` — includes upstream health probe
- `/metrics`
- `/v1/capabilities` — delegates to `EnterpriseCoreClient.capabilities()`
- `/v1/search` — delegates to `EnterpriseCoreClient.search()`
- `/v1/documents/ingest` — delegates to `EnterpriseCoreClient.ingest()`
- `/v1/evidence/{document_id}` — delegates to `EnterpriseCoreClient.evidence()`

Client errors become the `AppError` envelope through one exception handler (upstream 403 → 403
`EC_CAPABILITY_DENIED`, 404 → 404 `NOT_FOUND`, 5xx → 503 `EC_SERVICE_UNAVAILABLE`).

## Depends on
- `libs/dibaso_enterprise_core_client` — typed client for Enterprise Core
- `libs/dibaso_enterprise_core_contracts` — shared DTOs
- `libs/dibaso_common`

## Related docs
- `README.md`
- `AGENT_CHECKLIST_INDEX.md`
- `docs/architecture/external_services.md`
- `docs/architecture/enterprise_core_integration.md`
- `apps/enterprise_core_gateway/AGENT_CHECKLIST.md`
- `docs/architecture/observability_ai_runtime.md`

## Contributor notes
- Read the local `AGENT_CHECKLIST.md` before making non-trivial changes.
- This is a **gateway** — do not add RAG algorithms, embedding logic, or corpus management here.
- Keep examples, tests, and docs aligned with behavior.
- Prefer extending shared libraries over duplicating cross-cutting logic here.

## Architecture note
Enterprise Core is an external ORPRA.AI product. The OSS framework intentionally does not
ship any Enterprise Core internals. This gateway is the only integration surface — it
translates framework-native requests (with tenant context, auth, and tracing) into
Enterprise Core API calls. If Enterprise Core is unavailable, the gateway returns
graceful errors, not fallback RAG behavior.

## Runtime contract

Every dibaso backend service implements this minimum contract:

| Capability | Requirement |
|-----------|-------------|
| **Health** | `GET /health` returns `{"status": "ok", "service": "<name>"}` |
| **Metrics** | `GET /metrics` returns Prometheus exposition format |
| **Startup** | Uses `lifespan` async context manager for init/shutdown |
| **Request correlation** | `RequestContextMiddleware` binds `x-request-id` and `traceparent` |
| **Structured logging** | JSON logs via `configure_logging(SERVICE_NAME)` with request context |
| **Tracing** | `init_tracing(SERVICE_NAME)` with OTLP exporter |
| **Error handling** | `register_exception_handlers(app)` with `AppError` envelope |
| **HTTP security** | `configure_http_security(app)` for HTTPS redirect / trusted hosts |
| **Auth guard** | `enforce_safe_auth_configuration()` at startup |

See `docs/architecture/observability_ai_runtime.md` for details.

## Milestone status
Phase 1 is **signed off**. `enterprise_core_gateway` aligns to the shared observability baseline. See `ROADMAP.md` for current phase status.
