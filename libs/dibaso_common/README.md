# dibaso_common

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Purpose
`dibaso_common` is the shared Python infrastructure library for the public framework.

## Responsibilities
- security context models and extraction
- DB helpers (RLS transaction context, pools, SQLAlchemy Core metadata)
- event envelope normalisation (eventing/)
- runtime/build helpers
- JSON / serialization helpers
- observability bootstrap and shared request correlation primitives

## Important sub-areas
- `dibaso_common.security`
- `dibaso_common.db`
- `dibaso_common.eventing`
- `dibaso_common.runtime`
- `dibaso_common.observability`

### eventing
Platform-wide event envelope contract (`EventEnvelope`) and category taxonomy (`EventCategory`). CloudEvents-inspired but with no external dependency. Used by collaboration, worker, composition, and gateway subsystems to emit normalised events for SSE streams, inbox fan-out, and audit trails.

## Example
Use the RLS transaction wrapper:
```python
async with rls_connection(pool, ctx) as conn:
    rows = await conn.fetch("SELECT * FROM core.items")
```

## Related docs
- `libs/dibaso_common/AGENT_CHECKLIST.md`
- `libs/dibaso_common/src/dibaso_common/observability/README.md`
- `docs/architecture/phase0_hardening.md`
- `docs/development/realtime_delivery.md` — SSE and push delivery conventions

## Milestone status
Phase 1 is **signed off**. `dibaso_common` provides the shared substrate: security context, DB helpers, and the observability baseline. See `ROADMAP.md` for current phase status.
