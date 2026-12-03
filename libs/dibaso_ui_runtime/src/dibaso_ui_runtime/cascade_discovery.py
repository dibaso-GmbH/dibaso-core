"""Cascade discovery for generic entity delete (P1 implementation).

Discovers what depends on the row(s) targeted for deletion:

1. Real FK children via ``pg_constraint`` (with confdeltype partition into
   ``cascade`` / ``detach`` / ``blocker``).
2. Plugin-declared logical cascades (object-store files, derived caches, …).
3. Append-only history references — always reported as ``history_preserved``
   and NEVER mutated.

All counts are RLS-bound via ``rls_connection(pool, ctx)``.

See ``_devel/020_delete_cascade_plan.yaml`` sections 7 + 8.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any, Literal

from dibaso_common.db.sql import quote_ident
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call

__all__ = [
    "CascadeKind",
    "CascadeNode",
    "CascadeDeclaration",
    "discover_cascade",
]

CascadeKind = Literal["cascade", "detach", "blocker", "history_preserved"]

# pg_constraint.confdeltype mapping
_CONFDELTYPE_TO_KIND: dict[str, CascadeKind] = {
    "c": "cascade",  # ON DELETE CASCADE
    "n": "detach",  # ON DELETE SET NULL
    "d": "detach",  # ON DELETE SET DEFAULT (treated as detach for v1)
    "a": "blocker",  # ON DELETE NO ACTION
    "r": "blocker",  # ON DELETE RESTRICT
}


@dataclass(frozen=True)
class CascadeDeclaration:
    """Plugin-declared logical cascade (non-DB, e.g. object store)."""

    entity_key: str
    table_name: str
    label_key: str
    kind: CascadeKind
    count_callable: Callable[..., Awaitable[int]]


@dataclass
class CascadeNode:
    entity_key: str
    table_name: str
    label_key: str
    kind: CascadeKind
    row_count: int
    children: list[CascadeNode] = field(default_factory=list)
    sample: list[dict[str, Any]] | None = None


async def _fk_children(conn: Any, principal_table: str) -> list[dict[str, Any]]:
    """Return FK constraints whose target is ``principal_table``."""
    parent_schema, _, parent_name = principal_table.partition(".")
    if not parent_name:
        raise AppError(
            "ENTITY_DELETE_NOT_SUPPORTED",
            meta={
                "reason": "principal_table must be schema.table",
                "principal_table": principal_table,
            },
        )

    rows = await conn.fetch(
        """
        SELECT
            con.conname                    AS constraint_name,
            ns_c.nspname                   AS child_schema,
            rel_c.relname                  AS child_table,
            con.confdeltype                AS confdeltype,
            (
              SELECT array_agg(att.attname ORDER BY u.ord)
              FROM unnest(con.conkey) WITH ORDINALITY AS u(attnum, ord)
              JOIN pg_attribute att ON att.attrelid = con.conrelid AND att.attnum = u.attnum
            )                              AS child_cols,
            (
              SELECT array_agg(att.attname ORDER BY u.ord)
              FROM unnest(con.confkey) WITH ORDINALITY AS u(attnum, ord)
              JOIN pg_attribute att ON att.attrelid = con.confrelid AND att.attnum = u.attnum
            )                              AS parent_cols
        FROM pg_constraint con
        JOIN pg_class      rel_p ON rel_p.oid = con.confrelid
        JOIN pg_namespace  ns_p  ON ns_p.oid  = rel_p.relnamespace
        JOIN pg_class      rel_c ON rel_c.oid = con.conrelid
        JOIN pg_namespace  ns_c  ON ns_c.oid  = rel_c.relnamespace
        WHERE con.contype = 'f'
          AND ns_p.nspname = $1
          AND rel_p.relname = $2
        ORDER BY ns_c.nspname, rel_c.relname, con.conname
        """,
        parent_schema,
        parent_name,
    )
    return [dict(r) for r in rows]


@log_call("discover_cascade")
async def discover_cascade(
    *,
    ctx: Any,
    conn: Any,
    principal_table: str,
    pk_values: list[str],
    pk_column: str = "party_id",
    plugin_declarations: list[CascadeDeclaration] | None = None,
    history_tables: tuple[str, ...] = (
        "audit.event_log",
        "collab.notification_event",
        "workflow.biz_run_event",
    ),
    max_depth: int = 4,
) -> tuple[list[CascadeNode], dict[str, int]]:
    """Build the cascade tree and totals for ``pk_values``.

    The caller MUST already be inside ``rls_connection(...)`` so that
    every count is tenant-bound.
    """
    if max_depth < 1:
        raise AppError("ENTITY_DELETE_CASCADE_TOO_DEEP", meta={"max_depth": max_depth})
    if not pk_values:
        return [], {"autoDelete": 0, "detach": 0, "blockers": 0, "historyPreserved": 0}

    fks = await _fk_children(conn, principal_table)
    roots: list[CascadeNode] = []
    totals = {"autoDelete": 0, "detach": 0, "blockers": 0, "historyPreserved": 0}

    for fk in fks:
        # asyncpg may return pg "char" as bytes; normalise to str.
        raw = fk["confdeltype"]
        confdel = raw.decode("ascii") if isinstance(raw, (bytes, bytearray)) else str(raw)
        kind = _CONFDELTYPE_TO_KIND.get(confdel, "blocker")
        # Pick the child column aligned with the parent pk_column ordinal.
        try:
            idx = list(fk["parent_cols"]).index(pk_column)
        except ValueError:
            continue
        child_col = fk["child_cols"][idx]
        child_table = f"{fk['child_schema']}.{fk['child_table']}"
        count_row = await conn.fetchrow(
            f"SELECT count(*) AS n FROM {quote_ident(fk['child_schema'], fk['child_table'])} "  # noqa: S608 -- identifiers from pg_catalog or code constants, quoted via quote_ident; values are bind parameters
            f"WHERE {quote_ident(child_col)} = ANY($1::uuid[])",
            pk_values,
        )
        n = int(count_row["n"]) if count_row else 0
        node = CascadeNode(
            entity_key=child_table,
            table_name=child_table,
            label_key=f"entity.{fk['child_table']}.title_plural",
            kind=kind,
            row_count=n,
        )
        roots.append(node)
        if kind == "cascade":
            totals["autoDelete"] += n
        elif kind == "detach":
            totals["detach"] += n
        else:
            totals["blockers"] += n

    # Plugin-declared logical cascades.
    for decl in plugin_declarations or ():
        try:
            n = int(await decl.count_callable(ctx=ctx, pk_values=pk_values))
        except Exception as exc:  # noqa: BLE001 — plugin contract boundary
            raise AppError(
                "ENTITY_DELETE_NOT_SUPPORTED",
                meta={
                    "reason": "plugin cascade callable failed",
                    "plugin": decl.entity_key,
                    "error_text": str(exc)[:200],
                },
            ) from exc
        node = CascadeNode(
            entity_key=decl.entity_key,
            table_name=decl.table_name,
            label_key=decl.label_key,
            kind=decl.kind,
            row_count=n,
        )
        roots.append(node)
        if decl.kind == "cascade":
            totals["autoDelete"] += n
        elif decl.kind == "detach":
            totals["detach"] += n
        else:
            totals["blockers"] += n

    # History tables: report-only. NEVER mutated. We do a TEXT contains-check
    # for object_id / resource_urn so the dialog can warn the user that
    # historical entries about this record will remain.
    for tbl in history_tables:
        h_schema, _, h_name = tbl.partition(".")
        if not h_name:
            continue
        try:
            if h_name == "event_log":
                row = await conn.fetchrow(
                    f"SELECT count(*) AS n FROM {quote_ident(h_schema, h_name)} "  # noqa: S608 -- identifiers from pg_catalog or code constants, quoted via quote_ident; values are bind parameters
                    f"WHERE object_id = ANY($1::text[])",
                    pk_values,
                )
            elif h_name == "notification_event":
                row = await conn.fetchrow(
                    f"SELECT count(*) AS n FROM {quote_ident(h_schema, h_name)} "  # noqa: S608 -- identifiers from pg_catalog or code constants, quoted via quote_ident; values are bind parameters
                    f"WHERE resource_urn = ANY(SELECT 'urn:dibaso:entity:' || x FROM unnest($1::text[]) AS x)",
                    pk_values,
                )
            else:
                row = None
        except Exception:  # noqa: BLE001 — table may not exist in some envs
            row = None
        n = int(row["n"]) if row else 0
        if n == 0:
            continue
        node = CascadeNode(
            entity_key=tbl,
            table_name=tbl,
            label_key=f"entity.{h_name}.title_plural",
            kind="history_preserved",
            row_count=n,
        )
        roots.append(node)
        totals["historyPreserved"] += n

    return roots, totals
