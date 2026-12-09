# dibaso_query_catalog

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

Query catalog compiler, catalog writer, and validation. The catalog is compiled and stored but not yet used at runtime.

## Purpose

This library implements the core query catalog pipeline:

- **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`.
- **Repository** (`repository.py`): Inserts compiled contracts into `platform.query_catalog`.
- **Validation** (`validation.py`): Join safety, classification gates, and deterministic approval rules.

## Dependencies

- `dibaso-query-contracts` — Pydantic models and enums
- `dibaso-common` — errors and observability
- `asyncpg` — Async PostgreSQL driver

## Related docs

- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
- `libs/dibaso_query_introspection/README.md` — metadata scanning
