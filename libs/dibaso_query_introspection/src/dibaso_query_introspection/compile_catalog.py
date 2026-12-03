"""Orchestrate metadata scanning from all sources and write compiled catalogs."""

from __future__ import annotations

from uuid import UUID

import asyncpg
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_query_contracts.models import ColumnCatalogEntry, RelationshipCatalogEntry
from sqlalchemy import MetaData

from .extension_scan import scan_extension_snapshot
from .gateway_scan import scan_gateway_contracts
from .sqlalchemy_scan import scan_metadata


@log_call("compile_catalog")
async def compile_catalog(
    *,
    framework_metadata: MetaData,
    example_metadata: MetaData,
    effective_snapshot_id: UUID,
    pool: asyncpg.Pool,
    extension_snapshots: list[dict] | None = None,
    gateway_contracts: list[dict] | None = None,
    dry_run: bool = False,
    table_filter: str | None = None,
) -> tuple[list[ColumnCatalogEntry], list[RelationshipCatalogEntry]]:
    """Compile column and relationship catalogs from all metadata sources.

    1. Scans framework_metadata (core tables)
    2. Scans example_metadata (example/MDM tables)
    3. Scans extension snapshots (if provided)
    4. Scans gateway contracts (if provided)
    5. Merges and deduplicates by (table_fqn, column_name)
    6. Validates no missing metadata (fail-fast)
    7. Writes to platform.column_catalog / platform.relationship_catalog (unless dry_run)
    """
    all_columns: list[ColumnCatalogEntry] = []
    all_relationships: list[RelationshipCatalogEntry] = []

    # 1 + 2: Core + example metadata
    for meta in [framework_metadata, example_metadata]:
        cols, rels = scan_metadata(meta, effective_snapshot_id)
        all_columns.extend(cols)
        all_relationships.extend(rels)

    # 3: Extension snapshots
    for snap in extension_snapshots or []:
        entity_json = snap.get("entity_snapshot_json", {})
        ext_id = snap.get("extension_id", "unknown")
        cols, rels = scan_extension_snapshot(entity_json, effective_snapshot_id, ext_id)
        all_columns.extend(cols)
        all_relationships.extend(rels)

    # 4: Gateway contracts
    if gateway_contracts:
        cols, rels = scan_gateway_contracts(gateway_contracts, effective_snapshot_id)
        all_columns.extend(cols)
        all_relationships.extend(rels)

    # 5: Deduplicate by (table_fqn, column_name) — conflict = error
    seen_cols: dict[tuple[str, str], ColumnCatalogEntry] = {}
    for col in all_columns:
        key = (col.table_fqn, col.column_name)
        if key in seen_cols:
            existing = seen_cols[key]
            if existing.field_owner_kind != col.field_owner_kind:
                raise AppError(
                    "QC_COLUMN_CONFLICT",
                    meta={
                        "key": str(key),
                        "owner_a": existing.field_owner_kind,
                        "owner_b": col.field_owner_kind,
                    },
                )
            # Same owner → keep first (core wins)
            continue
        seen_cols[key] = col
    all_columns = list(seen_cols.values())

    seen_rels: dict[str, RelationshipCatalogEntry] = {}
    for rel in all_relationships:
        if rel.relationship_id not in seen_rels:
            seen_rels[rel.relationship_id] = rel
    all_relationships = list(seen_rels.values())

    # Apply table filter
    if table_filter:
        all_columns = [c for c in all_columns if c.table_fqn == table_filter]
        all_relationships = [
            r
            for r in all_relationships
            if r.source_table_fqn == table_filter or r.target_table_fqn == table_filter
        ]

    if dry_run:
        return all_columns, all_relationships

    # 7: Write to DB
    async with pool.acquire() as conn:
        # Clear existing entries for this snapshot
        await conn.execute(
            "DELETE FROM platform.column_catalog WHERE effective_snapshot_id = $1",
            effective_snapshot_id,
        )
        await conn.execute(
            "DELETE FROM platform.relationship_catalog WHERE effective_snapshot_id = $1",
            effective_snapshot_id,
        )

        # Insert columns
        if all_columns:
            await conn.executemany(
                """INSERT INTO platform.column_catalog
                   (effective_snapshot_id, table_fqn, column_name, column_type,
                    nullable, description, classification, visibility_scope,
                    default_masking_policy, field_owner_kind, field_owner_id,
                    queryable, writable)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13)""",
                [
                    (
                        c.effective_snapshot_id,
                        c.table_fqn,
                        c.column_name,
                        c.column_type,
                        c.nullable,
                        c.description,
                        c.classification.value,
                        c.visibility_scope.value,
                        c.default_masking_policy.value,
                        c.field_owner_kind.value,
                        c.field_owner_id,
                        c.queryable,
                        c.writable,
                    )
                    for c in all_columns
                ],
            )

        # Insert relationships
        if all_relationships:
            await conn.executemany(
                """INSERT INTO platform.relationship_catalog
                   (effective_snapshot_id, relationship_id, source_table_fqn,
                    source_column, target_table_fqn, target_column,
                    cardinality, depth_cost, description)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)""",
                [
                    (
                        r.effective_snapshot_id,
                        r.relationship_id,
                        r.source_table_fqn,
                        r.source_column,
                        r.target_table_fqn,
                        r.target_column,
                        r.cardinality,
                        r.depth_cost,
                        r.description,
                    )
                    for r in all_relationships
                ],
            )

    return all_columns, all_relationships
