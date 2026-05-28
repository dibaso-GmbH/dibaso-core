# dibaso_collaboration

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose
`dibaso_collaboration` is the shared collaboration library for the Collaboration Foundation. It contains contracts, domain models, repository functions, authorization helpers, event wrappers, and service orchestration — consumed by `core_api` routes and `job_worker` jobs.

## Responsibilities
- Pydantic request/response contracts for the collaboration API surface
- Domain enums (visibility scopes, thread kinds, delivery states, selector types)
- W3C-inspired annotation selector validation
- Collaboration-specific event wrappers around the platform `EventEnvelope`
- Async repository functions (asyncpg + RLS)
- Authorization enforcement (visibility inheritance, principal boundary)
- Service orchestration (create-with-event, fan-out helpers)
- SSE stream helpers for realtime collaboration events
- Test factories for collaboration fixtures

## Key modules
- `contracts.py` — Pydantic DTOs for API request/response
- `models.py` — domain enums (VisibilityScope, ThreadKind, DeliveryState, etc.)
- `selectors.py` — W3C Web Annotation selector validation
- `events.py` — collaboration event wrappers using `EventEnvelope`
- `repository.py` — async DB access with RLS
- `authorization.py` — visibility and boundary enforcement
- `services.py` — high-level service functions
- `sse.py` — SSE stream helper
- `testing.py` — test factories and helpers

## Related docs
- `_devel/006_collaboration_foundation_implementation.yaml`
- `_devel/006_collaboration_foundation_execution.yaml`
- `docs/development/realtime_delivery.md`
- `libs/dibaso_collaboration/AGENT_CHECKLIST.md`
