"""Scan SQLAlchemy MetaData (Column.info) into column and foreign-key relationship entries."""

from uuid import UUID

from dibaso_common.errors import AppError
from dibaso_query_contracts.models import (
    EXTERNAL_AI_LEVEL,
    AiLevel,
    ColumnCatalogEntry,
    RelationshipCatalogEntry,
)
from sqlalchemy import MetaData, PrimaryKeyConstraint, UniqueConstraint

_REQUIRED_INFO_KEYS = frozenset(
    {
        "description",
        "classification",
        "visibility_scope",
        "default_masking_policy",
        "field_owner_kind",
        "field_owner_id",
        "queryable",
        "writable",
    }
)


def scan_metadata(
    meta: MetaData, effective_snapshot_id: UUID | str
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    """Raise QC_MISSING_COLUMN_INFO if any column lacks a required Column.info key."""
    columns: list[ColumnCatalogEntry] = []
    relationships: list[RelationshipCatalogEntry] = []
    missing = 0
    for table in meta.sorted_tables:
        for col in table.columns:
            if not col.info.keys() >= _REQUIRED_INFO_KEYS:
                missing += 1
                continue
            columns.append(
                ColumnCatalogEntry.model_validate(
                    {k: col.info[k] for k in _REQUIRED_INFO_KEYS}
                    | {
                        "effective_snapshot_id": effective_snapshot_id,
                        "table_fqn": table.fullname,
                        "column_name": col.name,
                        "column_type": str(col.type),
                        "nullable": col.nullable,
                    }
                )
            )
        unique = {
            frozenset(c.columns)
            for c in (*table.constraints, *table.indexes)
            if isinstance(c, UniqueConstraint | PrimaryKeyConstraint) or getattr(c, "unique", False)
        }
        for constraint in table.foreign_key_constraints:
            for fk in constraint.elements:
                source = f"{table.fullname}.{fk.parent.name}"
                target = f"{fk.column.table.fullname}.{fk.column.name}"
                relationships.append(
                    RelationshipCatalogEntry(
                        effective_snapshot_id=effective_snapshot_id,
                        relationship_id=f"{source}__{target}",
                        source_table_fqn=table.fullname,
                        source_column=fk.parent.name,
                        target_table_fqn=fk.column.table.fullname,
                        target_column=fk.column.name,
                        cardinality="one_to_one"
                        if frozenset({fk.parent}) in unique
                        else "many_to_one",
                        description=f"FK {source} → {target}",
                    )
                )
    if missing:
        raise AppError("QC_MISSING_COLUMN_INFO", meta={"count": str(missing)})
    return columns, relationships


def audit_report(meta: MetaData, label: str = "metadata") -> str:
    """Markdown table of each column's classification and the level an external model gets."""
    rows = [
        (
            t.fullname,
            c.name,
            c.info.get("classification") if c.info.keys() >= _REQUIRED_INFO_KEYS else None,
        )
        for t in meta.sorted_tables
        for c in t.columns
    ]
    complete = sum(cls is not None for *_, cls in rows)
    return "\n".join(
        [
            f"# Column.info audit: {label}",
            "",
            f"Total: {len(rows)} columns, {complete} complete, {len(rows) - complete} incomplete",
            "",
            "| Table | Column | Classification | External model |",
            "|-------|--------|----------------|----------------|",
            *(
                f"| {t} | {c} | {cls or 'MISSING'} | {EXTERNAL_AI_LEVEL.get(cls, AiLevel.NONE)} |"
                for t, c, cls in rows
            ),
        ]
    )
