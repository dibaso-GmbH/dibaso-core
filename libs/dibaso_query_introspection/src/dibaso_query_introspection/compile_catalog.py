"""Merge all metadata scans and write platform.column_catalog / platform.relationship_catalog."""

from uuid import UUID

import asyncpg
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_query_contracts.models import ColumnCatalogEntry, RelationshipCatalogEntry
from sqlalchemy import MetaData

from .extension_scan import scan_extension_snapshot
from .sqlalchemy_scan import scan_metadata


@log_call("compile_catalog")
async def compile_catalog(
    conn: asyncpg.Connection,
    *,
    framework_metadata: MetaData,
    example_metadata: MetaData,
    snapshot_id: UUID | str,
    extension_snapshots: list[dict] | None = None,
) -> None:
    """Replace the snapshot's catalog rows; first source wins, two owner kinds per column fail."""
    scans = [scan_metadata(m, snapshot_id) for m in (framework_metadata, example_metadata)] + [
        scan_extension_snapshot(
            s.get("entity_snapshot_json", {}), snapshot_id, s.get("extension_id", "unknown")
        )
        for s in extension_snapshots or []
    ]
    columns: dict[tuple[str, str], ColumnCatalogEntry] = {}
    relationships: dict[str, RelationshipCatalogEntry] = {}
    for cols, rels in scans:
        for col in cols:
            key = (col.table_fqn, col.column_name)
            first = columns.setdefault(key, col)
            if first.field_owner_kind != col.field_owner_kind:
                raise AppError(
                    "QC_COLUMN_CONFLICT",
                    meta={
                        "key": str(key),
                        "owner_a": first.field_owner_kind,
                        "owner_b": col.field_owner_kind,
                    },
                )
        for rel in rels:
            relationships.setdefault(rel.relationship_id, rel)

    await conn.execute(
        "DELETE FROM platform.column_catalog WHERE effective_snapshot_id = $1", snapshot_id
    )
    await conn.execute(
        "DELETE FROM platform.relationship_catalog WHERE effective_snapshot_id = $1", snapshot_id
    )
    await conn.executemany(
        """INSERT INTO platform.column_catalog
           (effective_snapshot_id, table_fqn, column_name, column_type,
            nullable, description, classification, visibility_scope,
            default_masking_policy, field_owner_kind, field_owner_id,
            queryable, writable)
           VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13)""",
        [tuple(c.model_dump().values()) for c in columns.values()],
    )
    await conn.executemany(
        """INSERT INTO platform.relationship_catalog
           (effective_snapshot_id, relationship_id, source_table_fqn,
            source_column, target_table_fqn, target_column,
            cardinality, depth_cost, description)
           VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)""",
        [tuple(r.model_dump().values()) for r in relationships.values()],
    )
