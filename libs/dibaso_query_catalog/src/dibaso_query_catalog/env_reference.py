"""CRUD for platform.environment_reference."""

from __future__ import annotations

from typing import Any

import asyncpg
from dibaso_common.observability import log_call


@log_call("get_reference")
async def get_reference(
    pool: asyncpg.Pool,
    key: str,
    environment: str = "default",
) -> str | None:
    """Get the value of an environment reference."""
    row = await pool.fetchrow(
        "SELECT value FROM platform.environment_reference WHERE reference_key = $1 AND environment = $2",
        key,
        environment,
    )
    return row["value"] if row else None


@log_call("set_reference")
async def set_reference(
    pool: asyncpg.Pool,
    key: str,
    environment: str,
    reference_type: str,
    value: str,
    *,
    description: str = "",
) -> None:
    """Set an environment reference (upsert)."""
    await pool.execute(
        """INSERT INTO platform.environment_reference
           (reference_key, environment, reference_type, value, description)
           VALUES ($1, $2, $3, $4, $5)
           ON CONFLICT (reference_key) DO UPDATE
           SET environment = $2, reference_type = $3, value = $4,
               description = $5, updated_at = now()""",
        key,
        environment,
        reference_type,
        value,
        description,
    )


@log_call("list_references")
async def list_references(
    pool: asyncpg.Pool,
    environment: str = "default",
) -> list[dict[str, Any]]:
    """List all environment references for an environment."""
    rows = await pool.fetch(
        """SELECT reference_key, environment, reference_type, value, description
           FROM platform.environment_reference
           WHERE environment = $1
           ORDER BY reference_key""",
        environment,
    )
    return [dict(r) for r in rows]
