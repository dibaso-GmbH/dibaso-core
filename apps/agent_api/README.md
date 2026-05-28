# agent_api

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`agent_api` hosts the public orchestration examples and safe AI-facing flows for the framework. It demonstrates how prompts become plans, previews, HITL states, and deterministic follow-up actions.

## Responsibilities
- expose prompt-driven redesign previews
- demonstrate HITL-aware action routes
- host AI runtime demo endpoints
- keep final business truth delegated to `core_api`

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
uvicorn agent_api.main:app --host 0.0.0.0 --port 8020
```

Build image:
```bash
docker build -f apps/agent_api/Dockerfile -t dibaso/agent-api:local .
```

## Key endpoints
- `/health`
- `/metrics`
- `/v1/ai/demo/chat` *(demo — see below)*
- `/v1/ai/demo/stream` *(demo — see below)*
- `/v1/examples/extensions/*`

## Demo endpoints

The `/v1/ai/demo/*` routes are **development/testing aids**, not production
API surface. They are gated behind the `DIBASO_ENABLE_DEMO_ENDPOINTS`
environment variable:

| Value | Behaviour |
|-------|-----------|
| `1` / `true` (default) | Demo routes are mounted and visible in OpenAPI |
| `0` / unset in prod | Demo routes are **not** mounted |

**When to use:** local development, integration testing, CI smoke tests.

**When to disable:** production deployments, external-facing environments.

**Lifecycle plan:** these endpoints will be superseded by production
batch/conversation endpoints as the AI runtime matures. They are tagged
`ai-demo` in OpenAPI for easy identification.

## Depends on
- `libs/dibaso_ai_runtime`
- `libs/dibaso_common`
- `apps/core_api` for authoritative activation/persistence

## Related docs
- `README.md`
- `AGENT_CHECKLIST_INDEX.md`
- `apps/agent_api/AGENT_CHECKLIST.md`
- `docs/architecture/observability_ai_runtime.md`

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
Phase 1 (Headless deterministic core + MCP MVP) is **signed off**. `agent_api` hosts the public orchestration and AI-runtime paths. See `ROADMAP.md` for current phase status.


## Public flagship workflow
This component participates in the **Customer Master Data Stewardship** workflow. See `docs/examples/customer_master_data_stewardship.md`.
