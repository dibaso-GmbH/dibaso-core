# agent_api Alembic migrations

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
This directory holds the **service-owned Alembic migration stream** for `agent_api`.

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
alembic -c apps/agent_api/alembic.ini revision -m "describe_change"
```

Upgrade to head:
```bash
alembic -c apps/agent_api/alembic.ini upgrade head
```

## See also
- `apps/agent_api/README.md`
- `docs/architecture/modular_migrations.md`
- `apps/agent_api/AGENT_CHECKLIST.md`
