"""Applies an activation's migration SQL once per extension version, failing on checksum drift."""

import logging
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg

from .signing import text_checksum

logger = logging.getLogger(__name__)


async def _check_migration_state(
    conn: asyncpg.Connection,
    ext_id: str,
    ext_ver: str,
    migration_id: str,
    checksum: str,
) -> str | None:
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
    """Execute the migrations described in a migration plan."""
    items = migration_plan.get("items", [])
    results: list[dict[str, Any]] = []
    for item in items:
        classification = item.get("classification", "MANUAL")
        file_path = item.get("file", "")
        ext_id = item.get("extension_id", "")
        ext_ver = item.get("extension_version", "")
        migration_id = item.get("migration_id", file_path)

        if sql_loader and f"{ext_id}/{file_path}" in sql_loader:
            sql_text = sql_loader[f"{ext_id}/{file_path}"]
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

        cs = text_checksum(sql_text)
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
