# dibaso_query_contracts

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-25

Pydantic models and enumerations for the dibaso query catalog system.

## Purpose

This library defines the shared data contracts used across the query catalog pipeline:

- **Enumerations**: `QueryClass`, `ProjectionMode`, `OwnerKind`, `BundleMode`, `ApprovalMethod`, `FieldClassification`, `VisibilityScope`, `MaskingPolicy`
- **Catalog entries**: `ColumnCatalogEntry`, `RelationshipCatalogEntry`
- **Query models**: `QuerySpec` (source-controlled input), `QueryContract` (compiled output)

## Usage

```python
from dibaso_query_contracts import QuerySpec, QueryClass, FieldClassification

spec = QuerySpec(
    query_key="mdm.person/search_phonetic",
    query_class=QueryClass.LOOKUP,
    table_fqn="mdm.person",
    sql_template="SELECT party_id, full_name_key FROM mdm.person WHERE ...",
    classification=FieldClassification.CONFIDENTIAL,
)
```

## Dependencies

- `pydantic>=2.8`

## Related docs

- `libs/dibaso_query_catalog/README.md` — catalog compiler and runtime loader
- `libs/dibaso_query_introspection/README.md` — metadata scanning
