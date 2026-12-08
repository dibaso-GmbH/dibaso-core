"""platform.query_catalog access and audit trail; every load verifies sql_text against sha256."""

import hashlib
import json
from uuid import UUID

import asyncpg
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_query_contracts.models import QueryContract


def _row_to_contract(row: asyncpg.Record) -> QueryContract:
    if hashlib.sha256(row["sql_text"].encode()).hexdigest() != row["sha256"]:
        raise AppError(
            "QC_INTEGRITY_ERROR", meta={"detail": f"SHA-256 mismatch for {row['query_key']}"}
        )
    return QueryContract.model_validate(
        dict(row) | {k: json.loads(row[k]) for k in ("param_spec", "required_capabilities")}
    )


@log_call("load_approved_queries")
async def load_approved_queries(pool: asyncpg.Pool, snapshot_id: UUID) -> list[QueryContract]:
    rows = await pool.fetch(
        """SELECT * FROM platform.query_catalog
           WHERE effective_snapshot_id = $1 AND approval_status = 'APPROVED'
           ORDER BY query_key, query_version_ordinal""",
        snapshot_id,
    )
    return [_row_to_contract(r) for r in rows]


@log_call("load_query")
async def load_query(pool: asyncpg.Pool, snapshot_id: UUID, query_key: str) -> QueryContract | None:
    """Latest APPROVED version of query_key in the snapshot."""
    row = await pool.fetchrow(
        """SELECT * FROM platform.query_catalog
           WHERE effective_snapshot_id = $1 AND query_key = $2 AND approval_status = 'APPROVED'
           ORDER BY query_version_ordinal DESC
           LIMIT 1""",
        snapshot_id,
        query_key,
    )
    return _row_to_contract(row) if row else None


@log_call("insert_compiled")
async def insert_compiled(pool: asyncpg.Pool, contracts: list[QueryContract]) -> None:
    await pool.executemany(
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
    """Set approval_status and write the audit row in one transaction."""
    async with pool.acquire() as conn, conn.transaction():
        previous = await conn.fetchval(
            "SELECT approval_status FROM platform.query_catalog WHERE catalog_id = $1",
            catalog_id,
        )
        if previous is None:
            raise AppError("QC_ENTRY_NOT_FOUND", meta={"catalog_id": str(catalog_id)})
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
