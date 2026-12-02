"""FK deferrability discovery via pg_constraint.

Used at registration time when a plugin sets pk_rename_enabled=True.
Discovers every FK pointing at the plugin's table; refuses registration
if any are not deferrable, unless DIBASO_SKIP_FK_DEFERRABILITY_CHECK=1.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg

__all__ = [
    "APPEND_ONLY_TABLES",
    "FkChild",
    "discover_fk_children",
    "discover_fk_children_for_rewrite",
    "ensure_deferrable_fks",
]

log = logging.getLogger("dibaso.fk_discovery")

# Plan 120 P4 — canonical append-only history tables.
#
# These tables hold immutable references that MUST NOT be rewritten by
# any PK-rename path. Old ids are resolved at read time via
# ``ui.entity_identifier_alias`` instead. This set is the single source
# of truth so plugin authors cannot accidentally omit a table from
# their skip list. Extending this set requires a deliberate review and
# an accompanying alias-resolution path.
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
    """Like :func:`discover_fk_children`, with append-only tables removed.

    Use this from any PK-rewrite path so the caller cannot accidentally
    mutate ``audit.event_log`` / ``collab.notification_event`` rows.
    Old-id resolution for those tables goes through
    ``ui.entity_identifier_alias`` instead.
    """
    children = await discover_fk_children(conn, parent_schema, parent_table)
    return [c for c in children if (c.child_schema, c.child_table) not in APPEND_ONLY_TABLES]


@log_call("ensure_deferrable_fks")
async def ensure_deferrable_fks(
    conn: asyncpg.Connection, parent_schema: str, parent_table: str
) -> list[FkChild]:
    children = await discover_fk_children(conn, parent_schema, parent_table)
    bypass = os.environ.get("DIBASO_SKIP_FK_DEFERRABILITY_CHECK") == "1"
    bad = [c for c in children if not c.deferrable]
    if bad and not bypass:
        raise AppError(
            "PK_RENAME_FK_NOT_DEFERRABLE",
            meta={"constraint_name": bad[0].constraint_name},
        )
    if bad and bypass:
        log.warning(
            "FK deferrability check bypassed for %s.%s — %d non-deferrable: %s",
            parent_schema,
            parent_table,
            len(bad),
            [c.constraint_name for c in bad],
        )
    return children
