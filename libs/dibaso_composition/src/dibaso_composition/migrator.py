from __future__ import annotations

import hashlib
import logging
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg

logger = logging.getLogger(__name__)


def classify_sql_migration(sql_text: str) -> str:
    s = sql_text.upper()
    if any(
        tok in s
        for tok in [
            " DROP ",
            "DROP COLUMN",
            "DROP TABLE",
            "ALTER COLUMN",
            "RENAME COLUMN",
            "DELETE FROM",
            "TRUNCATE ",
        ]
    ):
        return "DESTRUCTIVE"
    if "ADD COLUMN" in s or "CREATE TABLE" in s or "CREATE INDEX" in s:
        return "ADDITIVE_SAFE"
    return "MANUAL"


def _checksum(sql_text: str) -> str:
    return hashlib.sha256(sql_text.encode()).hexdigest()


def build_migration_plan(items: list[dict[str, Any]]) -> dict[str, Any]:
    classes = [i["classification"] for i in items]
    additive_only = all(c == "ADDITIVE_SAFE" for c in classes) if classes else True
    return {
        "items": items,
        "zero_downtime_eligible": additive_only,
    }


async def _check_migration_state(
    conn: asyncpg.Connection,
    ext_id: str,
    ext_ver: str,
    migration_id: str,
    checksum: str,
) -> str | None:
    """Check if a migration was already applied.

    Returns:
        None if not applied, "skip" if same checksum, raises ValueError if drift.
    """
    row = await conn.fetchrow(
        """SELECT checksum FROM platform.extension_migration_state
           WHERE extension_id = $1 AND extension_version = $2 AND migration_id = $3""",
        ext_id,
        ext_ver,
        migration_id,
    )
    if row is None:
        return None
    if row["checksum"] == checksum:
        return "skip"
    raise AppError(
        "COMP_MIGRATION_DRIFT",
        meta={
            "ext_id": ext_id,
            "ext_ver": ext_ver,
            "migration_id": migration_id,
            "stored": row["checksum"],
            "computed": checksum,
        },
    )


async def _record_migration(
    conn: asyncpg.Connection,
    ext_id: str,
    ext_ver: str,
    migration_id: str,
    checksum: str,
    plan_id: str | None = None,
) -> None:
    """Record a successfully applied migration in extension_migration_state."""
    await conn.execute(
        """INSERT INTO platform.extension_migration_state
           (extension_id, extension_version, migration_id, checksum, applied_by_plan_id, status)
           VALUES ($1, $2, $3, $4, $5, 'APPLIED')""",
        ext_id,
        ext_ver,
        migration_id,
        checksum,
        plan_id,
    )


@log_call("execute_migration_plan")
async def execute_migration_plan(
    conn: asyncpg.Connection,
    migration_plan: dict[str, Any],
    *,
    sql_loader: dict[str, str] | None = None,
    plan_id: str | None = None,
) -> dict[str, Any]:
    """Execute the migrations described in a migration plan.

    Args:
        conn: An asyncpg connection (should be inside a transaction).
        migration_plan: The migration plan dict from ActivationPlan.migration_plan.
        sql_loader: Optional mapping of file paths to SQL text.  When provided,
            SQL is looked up here instead of from the filesystem.  This is used
            in integration tests and by the activation runner which pre-loads SQL.
        plan_id: Optional activation plan ID for audit tracking.

    Returns:
        A dict with ``executed`` (count), ``items`` (per-item results), and
        ``success`` (bool).
    """
    items = migration_plan.get("items", [])
    results: list[dict[str, Any]] = []
    for item in items:
        classification = item.get("classification", "MANUAL")
        file_path = item.get("file", "")
        ext_id = item.get("extension_id", "")
        ext_ver = item.get("extension_version", "")
        migration_id = item.get("migration_id", file_path)

        if sql_loader and file_path in sql_loader:
            sql_text = sql_loader[file_path]
        else:
            logger.warning(
                "migration_skip_no_sql",
                extra={"extension_id": ext_id, "file": file_path},
            )
            results.append(
                {
                    "extension_id": ext_id,
                    "file": file_path,
                    "status": "SKIPPED",
                    "reason": "no_sql_source",
                }
            )
            continue

        # Idempotency check via extension_migration_state
        cs = _checksum(sql_text)
        state = await _check_migration_state(conn, ext_id, ext_ver, migration_id, cs)
        if state == "skip":
            logger.info(
                "migration_skip_already_applied",
                extra={"extension_id": ext_id, "migration_id": migration_id},
            )
            results.append(
                {
                    "extension_id": ext_id,
                    "file": file_path,
                    "status": "SKIPPED",
                    "reason": "already_applied",
                }
            )
            continue

        logger.info(
            "migration_execute",
            extra={
                "extension_id": ext_id,
                "extension_version": ext_ver,
                "file": file_path,
                "classification": classification,
            },
        )
        await conn.execute(sql_text)
        await _record_migration(conn, ext_id, ext_ver, migration_id, cs, plan_id)
        results.append(
            {
                "extension_id": ext_id,
                "file": file_path,
                "status": "APPLIED",
                "classification": classification,
            }
        )

    return {
        "executed": sum(1 for r in results if r["status"] == "APPLIED"),
        "items": results,
        "success": all(r["status"] in ("APPLIED", "SKIPPED") for r in results),
    }
