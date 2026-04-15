# dibaso_query_introspection

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-25

SQLAlchemy and extension metadata scanning for the query catalog pipeline.

## Purpose

This library scans metadata sources and produces `ColumnCatalogEntry` and `RelationshipCatalogEntry` objects:

- **sqlalchemy_scan** (`sqlalchemy_scan.py`): Scans SQLAlchemy `MetaData` objects (framework + example), reads `Column.info` dicts, emits catalog entries.
- **extension_scan** (`extension_scan.py`): Scans CCF extension snapshots for extension-owned columns and relationships.
- **gateway_scan** (`gateway_scan.py`): Stub for future gateway contract metadata scanning.
- **compile_catalog** (`compile_catalog.py`): Orchestrator that merges all scan sources, deduplicates, validates, and writes to `platform.column_catalog` / `platform.relationship_catalog`.

## Dependencies

- `dibaso-common` — SQLAlchemy metadata, database utilities
- `dibaso-query-contracts` — Pydantic models and enums
- `sqlalchemy>=2.0`

## Related docs

- `libs/dibaso_query_contracts/README.md` — Pydantic models and enums
- `libs/dibaso_query_catalog/README.md` — catalog compiler and runtime loader
