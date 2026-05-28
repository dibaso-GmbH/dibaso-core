# enterprise_core_gateway Alembic migrations

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
This directory holds the **service-owned Alembic migration stream** for `enterprise_core_gateway`.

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
alembic -c apps/enterprise_core_gateway/alembic.ini revision -m "describe_change"
```

Upgrade to head:
```bash
alembic -c apps/enterprise_core_gateway/alembic.ini upgrade head
```

## See also
- `apps/enterprise_core_gateway/README.md`
- `docs/architecture/modular_migrations.md`
- `apps/enterprise_core_gateway/AGENT_CHECKLIST.md`
