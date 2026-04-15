# dibaso_common.observability

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
This package contains the shared observability substrate used by dibaso backend services.

## Responsibilities
- request and trace correlation context
- JSON logging helpers
- tracing bootstrap/helpers
- Prometheus-oriented metric helpers
- request middleware
- audit payload helpers
- test support for observability contracts

## Design rule
Every backend service should consume these primitives consistently rather than inventing service-local logging/tracing behavior.

## Related docs
- `docs/architecture/observability_ai_runtime.md`
- `libs/dibaso_common/src/dibaso_common/observability/AGENT_CHECKLIST.md`
- `apps/core_api/README.md`
- `apps/agent_api/README.md`

## Milestone status
Phase 1 is **signed off**. Observability gaps, redaction behavior, metrics coverage, and domain span requirements are resolved. See `ROADMAP.md` for current phase status.
