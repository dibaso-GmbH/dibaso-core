"""FK children of a table from pg_constraint, for PK renames: they must be deferrable, and append-only history tables are never rewritten (old ids resolve through ``ui.entity_identifier_alias``)."""

import logging
import os
from dataclasses import dataclass

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg

log = logging.getLogger("dibaso.fk_discovery")

APPEND_ONLY_TABLES: frozenset[tuple[str, str]] = frozenset(
    {
        ("audit", "event_log"),
        ("collab", "notification_event"),
        ("platform", "extension_approval_event"),
    }
)


@dataclass(frozen=True, slots=True)
class FkChild:
    constraint_name: str
    child_schema: str
    child_table: str
    child_columns: tuple[str, ...]
    parent_columns: tuple[str, ...]
    deferrable: bool


@log_call("discover_fk_children")
async def discover_fk_children(
    conn: asyncpg.Connection, parent_schema: str, parent_table: str
) -> list[FkChild]:
    rows = await conn.fetch(
        """
        SELECT
          c.conname AS constraint_name,
          ns.nspname AS child_schema,
          cl.relname AS child_table,
          array(
            SELECT attname FROM pg_attribute
            WHERE attrelid = c.conrelid AND attnum = ANY(c.conkey)
            ORDER BY array_position(c.conkey, attnum)
          ) AS child_columns,
          array(
            SELECT attname FROM pg_attribute
            WHERE attrelid = c.confrelid AND attnum = ANY(c.confkey)
            ORDER BY array_position(c.confkey, attnum)
          ) AS parent_columns,
          c.condeferrable AS deferrable
        FROM pg_constraint c
        JOIN pg_class cl ON cl.oid = c.conrelid
        JOIN pg_namespace ns ON ns.oid = cl.relnamespace
        JOIN pg_class parent ON parent.oid = c.confrelid
        JOIN pg_namespace parent_ns ON parent_ns.oid = parent.relnamespace
        WHERE c.contype = 'f'
          AND parent_ns.nspname = $1
          AND parent.relname = $2
        """,
        parent_schema,
        parent_table,
    )
    return [
        FkChild(
            constraint_name=r["constraint_name"],
            child_schema=r["child_schema"],
            child_table=r["child_table"],
            child_columns=tuple(r["child_columns"]),
            parent_columns=tuple(r["parent_columns"]),
            deferrable=r["deferrable"],
        )
        for r in rows
    ]


@log_call("discover_fk_children_for_rewrite")
async def discover_fk_children_for_rewrite(
    conn: asyncpg.Connection, parent_schema: str, parent_table: str
) -> list[FkChild]:
    """FK children without the append-only history tables; use this from any PK-rewrite path."""
    children = await discover_fk_children(conn, parent_schema, parent_table)
    return [c for c in children if (c.child_schema, c.child_table) not in APPEND_ONLY_TABLES]


@log_call("ensure_deferrable_fks")
async def ensure_deferrable_fks(
    conn: asyncpg.Connection, parent_schema: str, parent_table: str
) -> list[FkChild]:
    """Raise unless every FK child is deferrable; ``DIBASO_SKIP_FK_DEFERRABILITY_CHECK=1`` only warns."""
    children = await discover_fk_children(conn, parent_schema, parent_table)
    bad = [c for c in children if not c.deferrable]
    if not bad:
        return children
    if os.environ.get("DIBASO_SKIP_FK_DEFERRABILITY_CHECK") != "1":
        raise AppError(
            "PK_RENAME_FK_NOT_DEFERRABLE", meta={"constraint_name": bad[0].constraint_name}
        )
    log.warning(
        "FK deferrability check bypassed for %s.%s — %d non-deferrable: %s",
        parent_schema,
        parent_table,
        len(bad),
        [c.constraint_name for c in bad],
    )
    return children
