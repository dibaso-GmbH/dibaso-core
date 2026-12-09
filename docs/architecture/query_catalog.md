# Query Catalog Architecture

## Overview

The query catalog is a snapshot-aware, compiled registry of read-only SQL contracts. Each `QueryContract` entry in `platform.query_catalog` is tied to an immutable `extension_snapshot`. The catalog is compiled and stored but not yet used at runtime: services still run their own SQL.

## Core concepts

### Snapshot-aware reads
Every query contract is scoped to an `effective_snapshot_id`. When an extension is activated or deactivated, a new snapshot is created, and the catalog is recompiled for that snapshot. This ensures:
- Extension-owned fields appear only when the extension is active.
- Rollbacks instantly restore the previous catalog state by pointing to the prior snapshot.

### Column catalog
`platform.column_catalog` stores per-column metadata produced by the introspection pipeline:
- SQLAlchemy `Column.info` dicts are the source of truth for core/example columns.
- Extension manifest patches are the source of truth for extension-owned columns.
- Every column carries 8 required metadata keys: `description`, `classification`, `visibility_scope`, `default_masking_policy`, `field_owner_kind`, `field_owner_id`, `queryable`, `writable`.

### Relationship catalog
`platform.relationship_catalog` stores declared join paths (ForeignKey-derived) with cardinality and depth cost. The compiler rejects any JOIN that does not reference a declared relationship.

### Query catalog
`platform.query_catalog` stores compiled read contracts with:
- Deterministic hashing (`sha256` for SQL text, `query_revision_hash` for full spec).
- An `approval_status` column (compiled entries start as `PENDING`) and an audit table, `platform.query_catalog_audit`; no code changes the status yet.

## Compilation pipeline

```
SQLAlchemy MetaData ──┐
                      ├──> sqlalchemy_scan ──┐
Extension snapshots ──┤                      ├──> compile_catalog ──> column_catalog
                      ├──> extension_scan ───┤                       relationship_catalog
Gateway contracts ────┤                      │
                      └──> gateway_scan ─────┘

Query specs (YAML) ──> compiler ──> query_catalog
```

## Libraries

| Library | Purpose |
|---------|---------|
| `dibaso_query_contracts` | Pydantic models, enums (leaf dependency) |
| `dibaso_query_introspection` | Metadata scanning pipeline |
| `dibaso_query_catalog` | Compiler, catalog writer, validation |
