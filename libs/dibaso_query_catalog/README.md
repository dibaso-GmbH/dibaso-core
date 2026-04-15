# dibaso_query_catalog

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-25

Query catalog compiler, repository, runtime loader, and snapshot-aware cache.

## Purpose

This library implements the core query catalog pipeline:

- **Compiler** (`compiler.py`): Turns `QuerySpec` definitions into compiled `QueryContract` entries stored in `platform.query_catalog`.
- **Repository** (`repository.py`): Async CRUD for `platform.query_catalog` and `platform.query_catalog_audit`.
- **Runtime Loader** (`runtime_loader.py`): High-level API for resolving queries at runtime with SHA-256 integrity checks.
- **Cache** (`cache.py`): In-process snapshot-aware cache keyed by `(snapshot_id, query_key)`.
- **Validation** (`validation.py`): Join safety, classification gates, and deterministic approval rules.
- **Env Reference** (`env_reference.py`): CRUD for `platform.environment_reference`.

## Dependencies

- `dibaso-query-contracts` — Pydantic models and enums
- `dibaso-common` — Database utilities, SQLAlchemy metadata
- `asyncpg` — Async PostgreSQL driver

## Related docs

- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
- `libs/dibaso_query_introspection/README.md` — metadata scanning
