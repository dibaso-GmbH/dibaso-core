"""Scan SQLAlchemy MetaData objects and produce catalog entries."""

from __future__ import annotations

from uuid import UUID

from dibaso_common.errors import AppError
from dibaso_query_contracts.models import (
    ColumnCatalogEntry,
    FieldClassification,
    MaskingPolicy,
    OwnerKind,
    RelationshipCatalogEntry,
    VisibilityScope,
)
from sqlalchemy import MetaData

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
    meta: MetaData,
    effective_snapshot_id: UUID,
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    """Scan a SQLAlchemy MetaData and return catalog entries.

    Raises ValueError if any column is missing required Column.info keys.
    """
    columns: list[ColumnCatalogEntry] = []
    relationships: list[RelationshipCatalogEntry] = []
    errors: list[str] = []

    for table in meta.sorted_tables:
        table_fqn = table.fullname  # e.g. "platform.extension_package"

        for col in table.columns:
            info = col.info or {}
            missing = _REQUIRED_INFO_KEYS - set(info.keys())
            if missing:
                errors.append(f"{table_fqn}.{col.name}: missing info keys {missing}")
                continue

            columns.append(
                ColumnCatalogEntry(
                    effective_snapshot_id=effective_snapshot_id,
                    table_fqn=table_fqn,
                    column_name=col.name,
                    column_type=str(col.type),
                    nullable=col.nullable if col.nullable is not None else True,
                    description=info["description"],
                    classification=FieldClassification(info["classification"]),
                    visibility_scope=VisibilityScope(info["visibility_scope"]),
                    default_masking_policy=MaskingPolicy(info["default_masking_policy"]),
                    field_owner_kind=OwnerKind(info["field_owner_kind"]),
                    field_owner_id=info["field_owner_id"],
                    queryable=info["queryable"],
                    writable=info["writable"],
                )
            )

        # Discover FK relationships
        for fk_constraint in table.foreign_key_constraints:
            for fk in fk_constraint.elements:
                source_col = fk.parent.name
                target_table_fqn = fk.column.table.fullname
                target_col = fk.column.name
                rel_id = f"{table_fqn}.{source_col}__{target_table_fqn}.{target_col}"
                cardinality = "many_to_one" if fk.parent.nullable else "one_to_one"

                relationships.append(
                    RelationshipCatalogEntry(
                        effective_snapshot_id=effective_snapshot_id,
                        relationship_id=rel_id,
                        source_table_fqn=table_fqn,
                        source_column=source_col,
                        target_table_fqn=target_table_fqn,
                        target_column=target_col,
                        cardinality=cardinality,
                        depth_cost=1,
                        description=f"FK {table_fqn}.{source_col} → {target_table_fqn}.{target_col}",
                    )
                )

    if errors:
        raise AppError(
            "QC_MISSING_COLUMN_INFO",
            meta={"count": str(len(errors))},
        )

    return columns, relationships


def audit_report(meta: MetaData, label: str = "metadata") -> str:
    """Produce a human-readable audit report of metadata coverage."""
    lines = [f"# Column.info audit: {label}", ""]
    lines.append("| Table | Column | Has info | Keys |")
    lines.append("|-------|--------|----------|------|")

    total = 0
    complete = 0
    for table in meta.sorted_tables:
        for col in table.columns:
            total += 1
            info = col.info or {}
            has_all = set(info.keys()) >= _REQUIRED_INFO_KEYS
            if has_all:
                complete += 1
            status = "OK" if has_all else "MISSING"
            keys = ", ".join(sorted(info.keys())) if info else "(none)"
            lines.append(f"| {table.fullname} | {col.name} | {status} | {keys} |")

    lines.insert(2, f"Total: {total} columns, {complete} complete, {total - complete} incomplete")
    lines.insert(3, "")
    return "\n".join(lines)
