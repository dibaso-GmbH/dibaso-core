# Agent Checklist — dibaso_query_catalog

**Audience:** AI agents first, humans second
**Last reviewed:** 2026-12-09

## Purpose

Guard rails for the query catalog compiler, catalog writer, and validation. The catalog is compiled and stored but not yet used at runtime.

## Stop conditions
- All DB access must go through asyncpg pool — never create connections directly.
- Never modify `sql_text` after compiling — the catalog is immutable once compiled.

## Guardrails
- Write SQL (`_WRITE_SQL` in `compiler.py`: INSERT, UPDATE, DELETE, MERGE, DDL, GRANT/REVOKE, COPY, CALL, DO, …) must never be stored in the query catalog — it is read-only contracts only.

## See also

- `libs/dibaso_query_catalog/README.md` — full library documentation
- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
