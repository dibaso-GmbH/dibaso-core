# infra/postgres

**Audience:** operators, developers, and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
This directory defines the framework-side PostgreSQL integration boundaries:
- bootstrap SQL for the local stack
- base schema guidance
- extension layering guidance
- migration ownership rules

## Important subdirectory
- `initdb/` — bootstrap SQL used by the local compose stack

## Design rules
- framework-owned base schema belongs here
- service-owned schema evolution belongs in the owning service's Alembic stream
- downstream/private repos should layer domain schemas on top rather than editing framework base files in place
- RLS remains the primary tenant isolation boundary

## Related docs
- `infra/postgres/initdb/README.md`
- `docs/architecture/modular_migrations.md`
- `docs/architecture/core_composition_framework.md`
