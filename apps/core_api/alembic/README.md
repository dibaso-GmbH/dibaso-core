# core_api Alembic migrations

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Purpose
This directory holds the **service-owned Alembic migration stream** for `core_api`.

## Migration layout

| Revision | Name | Content |
|----------|------|---------|
| `0001` | `baseline` | Push subscriptions, workflow trace columns, phonetic/normalisation columns on person, semantic place tables, location norm_version |
| `0002` | `composition_framework` | Extension lifecycle tables, query catalog, column/relationship introspection, migration state ledger, environment references |

All DDL uses `IF NOT EXISTS` / `ADD COLUMN IF NOT EXISTS` so migrations
are idempotent with `infra/postgres/initdb/` scripts.

**Extension data migrations** (e.g. `examples/customer_notes_extension/sql/`)
are managed by the CCF migrator and are NOT part of this Alembic stream.

## Rules
- Additive, zero/near-zero-downtime changes are preferred.
- Do not edit old revisions after they have been committed.
- Keep migration names descriptive and ordered.
- If a migration changes API/UI/tool behavior, update:
  - tests
  - example artifacts
  - relevant README/checklist docs

## Typical commands
Create a revision:
```bash
alembic -c apps/core_api/alembic.ini revision -m "describe_change"
```

Upgrade to head:
```bash
alembic -c apps/core_api/alembic.ini upgrade head
```

## See also
- `apps/core_api/README.md`
- `docs/architecture/modular_migrations.md`
- `apps/core_api/AGENT_CHECKLIST.md`
