# Agent Checklist — dibaso_query_catalog

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-03-25

## Purpose

Guard rails for the query catalog compiler, repository, runtime loader, and snapshot-aware cache.

## Stop conditions
- All DB access must go through asyncpg pool — never create connections directly.
- All reads must use `platform.query_catalog` entries with `approval_status = 'APPROVED'` unless explicitly in dry-run mode.
- Never modify `sql_text` at runtime — the catalog is immutable once compiled.
- SHA-256 integrity checks are mandatory on every load from DB.

## Guardrails
- The cache is keyed by `(effective_snapshot_id, query_key)` — snapshots are immutable, so no TTL is needed.
- Status changes must always write an audit row to `platform.query_catalog_audit`.
- Write SQL (INSERT/UPDATE/DELETE) must never be stored in the query catalog — it is read-only contracts only.

## See also

- `libs/dibaso_query_catalog/README.md` — full library documentation
- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
