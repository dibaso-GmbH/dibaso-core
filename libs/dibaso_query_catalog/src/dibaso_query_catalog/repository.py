"""Async repository for platform.query_catalog CRUD."""

from __future__ import annotations

import json
from uuid import UUID

import asyncpg
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_query_contracts.models import (
    BundleMode,
    FieldClassification,
    OwnerKind,
    ProjectionMode,
    QueryClass,
    QueryContract,
    VisibilityScope,
)


def _row_to_contract(row: asyncpg.Record) -> QueryContract:
    return QueryContract(
        catalog_id=row["catalog_id"],
        effective_snapshot_id=row["effective_snapshot_id"],
        query_key=row["query_key"],
        query_version_ordinal=row["query_version_ordinal"],
        query_class=QueryClass(row["query_class"]),
        sql_text=row["sql_text"],
        param_spec=json.loads(row["param_spec"]),
        sha256=row["sha256"],
        query_revision_hash=row["query_revision_hash"],
        owner_kind=OwnerKind(row["owner_kind"]),
        owner_id=row["owner_id"],
        projection_mode=ProjectionMode(row["projection_mode"]),
        bundle_mode=BundleMode(row["bundle_mode"]),
        classification=FieldClassification(row["classification"]),
        visibility_scope=VisibilityScope(row["visibility_scope"]),
        required_capabilities=json.loads(row["required_capabilities"]),
        approval_status=row["approval_status"],
        approved_by=row["approved_by"],
    )


@log_call("load_approved_queries")
async def load_approved_queries(
    pool: asyncpg.Pool,
    snapshot_id: UUID,
) -> list[QueryContract]:
    """Load all APPROVED query contracts for a given snapshot."""
    rows = await pool.fetch(
        """SELECT catalog_id, effective_snapshot_id, query_key,
                  query_version_ordinal, query_class, sql_text,
                  param_spec, sha256, query_revision_hash,
                  owner_kind, owner_id, projection_mode, bundle_mode,
                  classification, visibility_scope, required_capabilities,
                  approval_status, approved_by
           FROM platform.query_catalog
           WHERE effective_snapshot_id = $1 AND approval_status = 'APPROVED'
           ORDER BY query_key, query_version_ordinal""",
        snapshot_id,
    )
    return [_row_to_contract(r) for r in rows]


@log_call("load_query")
async def load_query(
    pool: asyncpg.Pool,
    snapshot_id: UUID,
    query_key: str,
) -> QueryContract | None:
    """Load the latest APPROVED version of a specific query."""
    row = await pool.fetchrow(
        """SELECT catalog_id, effective_snapshot_id, query_key,
                  query_version_ordinal, query_class, sql_text,
                  param_spec, sha256, query_revision_hash,
                  owner_kind, owner_id, projection_mode, bundle_mode,
                  classification, visibility_scope, required_capabilities,
                  approval_status, approved_by
           FROM platform.query_catalog
           WHERE effective_snapshot_id = $1
             AND query_key = $2
             AND approval_status = 'APPROVED'
           ORDER BY query_version_ordinal DESC
           LIMIT 1""",
        snapshot_id,
        query_key,
    )
    return _row_to_contract(row) if row else None


@log_call("insert_compiled")
async def insert_compiled(
    pool: asyncpg.Pool,
    contracts: list[QueryContract],
) -> None:
    """Insert compiled query contracts into the catalog."""
    async with pool.acquire() as conn:
        await conn.executemany(
            """INSERT INTO platform.query_catalog
               (effective_snapshot_id, query_key, query_version_ordinal,
                query_class, sql_text, param_spec, sha256, query_revision_hash,
                owner_kind, owner_id, projection_mode, bundle_mode,
                classification, visibility_scope, required_capabilities,
                approval_status)
               VALUES ($1,$2,$3,$4,$5,$6::jsonb,$7,$8,$9,$10,$11,$12,$13,$14,$15::jsonb,$16)""",
            [
                (
                    c.effective_snapshot_id,
                    c.query_key,
                    c.query_version_ordinal,
                    c.query_class.value,
                    c.sql_text,
                    json.dumps(c.param_spec),
                    c.sha256,
                    c.query_revision_hash,
                    c.owner_kind.value,
                    c.owner_id,
                    c.projection_mode.value,
                    c.bundle_mode.value,
                    c.classification.value,
                    c.visibility_scope.value,
                    json.dumps(c.required_capabilities),
                    c.approval_status,
                )
                for c in contracts
            ],
        )


@log_call("update_status")
async def update_status(
    pool: asyncpg.Pool,
    catalog_id: UUID,
    new_status: str,
    *,
    changed_by: UUID | None = None,
    reason: str | None = None,
) -> None:
    """Update approval status and write an audit row."""
    async with pool.acquire() as conn, conn.transaction():
        row = await conn.fetchrow(
            "SELECT approval_status FROM platform.query_catalog WHERE catalog_id = $1",
            catalog_id,
        )
        if not row:
            raise AppError("QC_ENTRY_NOT_FOUND", meta={"catalog_id": str(catalog_id)})

        previous = row["approval_status"]
        await conn.execute(
            """UPDATE platform.query_catalog
                   SET approval_status = $1, approved_by = $2,
                       approved_at = CASE WHEN $1 = 'APPROVED' THEN now() ELSE NULL END,
                       updated_at = now()
                   WHERE catalog_id = $3""",
            new_status,
            changed_by,
            catalog_id,
        )
        await conn.execute(
            """INSERT INTO platform.query_catalog_audit
                   (catalog_id, previous_status, new_status, changed_by, reason)
                   VALUES ($1, $2, $3, $4, $5)""",
            catalog_id,
            previous,
            new_status,
            changed_by,
            reason,
        )
