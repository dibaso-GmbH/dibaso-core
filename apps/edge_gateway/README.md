# edge_gateway

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`edge_gateway` is a **scaffold/placeholder** for the public edge/robotics integration surface. It is intended to demonstrate how an on-prem edge service would fit into the framework without putting proprietary adapters in the public repo.

> **Implementation status:** Scaffold only — exposes health/metrics endpoints but no production edge logic.
> **Roadmap:** Substantive implementation is planned for Phase 7 (Vertical Domain Packs and Edge Execution). See `ROADMAP.md`.

## Responsibilities
- expose health/metrics and edge lifecycle hooks
- reserve the integration point for robotics or external edge execution
- stay minimal and framework-oriented

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
python -m edge_gateway.main
```

Build image:
```bash
docker build -f apps/edge_gateway/Dockerfile -t dibaso/edge-gateway:local .
```

## Key endpoints
- `/health`
- `/metrics`
- `/v1/robotics/dispatch` — stub, echoes the task with the caller's tenant

## Depends on
- `libs/dibaso_common`
- future robotics/edge pack work

## Related docs
- `README.md`
- `ROADMAP.md`
- `apps/edge_gateway/AGENT_CHECKLIST.md`

## Contributor notes
- Read the local `AGENT_CHECKLIST.md` before making non-trivial changes.
- Keep examples, tests, and docs aligned with behavior.
- Prefer extending shared libraries over duplicating cross-cutting logic here.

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
`edge_gateway` is not a primary Phase 1 blocker, but it aligns to the shared observability conventions. Phase 1 is **signed off**. See `ROADMAP.md` for current phase status.
