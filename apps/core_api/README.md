# core_api

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Purpose
`core_api` is the deterministic backend surface for the public framework. It owns framework-level APIs, service-owned migrations, UI metadata/data endpoints, extension composition endpoints, and session bootstrap primitives.

## Responsibilities
- expose deterministic HTTP APIs
- expose UI metadata and UI data endpoints
- expose extension composition, activation planning, and **activation execution** endpoints
- enforce security context and RLS handoff
- own framework-level Alembic migrations

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
uvicorn core_api.main:app --host 0.0.0.0 --port 8010
```

Build image:
```bash
docker build -f apps/core_api/Dockerfile -t dibaso/core-api:local .
```

## Key endpoints
- `/health`
- `/metrics`
- `/v1/session`
- `/v1/ui/entities/:entity/schema`
- `/v1/ui/views/:entity/:viewKey/list`
- `/v1/ui/data/:entity/list`
- `/v1/extensions/plan`
- `/v1/extensions/activate`
- `/v1/collab/threads` — create/list discussion threads
- `/v1/collab/comments` — create/list comments
- `/v1/collab/annotations` — create/list annotations
- `/v1/collab/inbox` — list notification inbox
- `/v1/collab/inbox/:id/read` — mark inbox item read
- `/v1/collab/inbox/:id/dismiss` — dismiss inbox item
- `/v1/collab/stream` — SSE event stream

## Depends on
- `libs/dibaso_common`
- `libs/dibaso_examples`
- `libs/dibaso_composition`
- `libs/dibaso_collaboration`
- PostgreSQL / Alembic / RLS

## Related docs
- `README.md`
- `AGENT_CHECKLIST_INDEX.md`
- `apps/core_api/AGENT_CHECKLIST.md`
- `docs/architecture/core_composition_framework.md`
- `docs/architecture/modular_migrations.md`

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
Phase 1 (Headless deterministic core + MCP MVP) is **signed off**. `core_api` provides deterministic APIs, session/auth bootstrap, observability baseline, and the authoritative backend endpoints. See `ROADMAP.md` for current phase status.


## Public flagship workflow
This component participates in the **Customer Master Data Stewardship** workflow. See `docs/examples/customer_master_data_stewardship.md`.
