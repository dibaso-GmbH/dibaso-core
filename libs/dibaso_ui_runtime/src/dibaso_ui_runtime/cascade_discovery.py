"""Delete cascade discovery: FK children from pg_constraint plus append-only history rows, reported and never mutated; a history table the schema lacks counts as zero."""

from dataclasses import dataclass
from typing import Any, Literal

from dibaso_common.db.sql import ident_sql
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call

CascadeKind = Literal["cascade", "detach", "blocker", "history_preserved"]

_KIND_BY_CONFDELTYPE: dict[str, CascadeKind] = {"c": "cascade", "n": "detach", "d": "detach"}
_TOTAL_BY_KIND = {
    "cascade": "autoDelete",
    "detach": "detach",
    "blocker": "blockers",
    "history_preserved": "historyPreserved",
}
_HISTORY_COUNTS = {
    ("audit", "event_log"): (
        "SELECT count(*) FROM audit.event_log WHERE object_id = ANY($1::text[])"
    ),
    ("collab", "notification_event"): (
        "SELECT count(*) FROM collab.notification_event WHERE resource_urn"
        " = ANY(SELECT 'urn:dibaso:entity:' || x FROM unnest($1::text[]) AS x)"
    ),
}


@dataclass
class CascadeNode:
    table_name: str
    label_key: str
    kind: CascadeKind
    row_count: int


@log_call("discover_cascade")
async def discover_cascade(
    *, conn: Any, principal_table: str, pk_values: list[str], pk_column: str
) -> tuple[list[CascadeNode], dict[str, int]]:
    """Cascade roots and totals for ``pk_values``; ``conn`` must be an RLS connection."""
    parent_schema, _, parent_name = principal_table.partition(".")
    if not parent_name:
        raise AppError(
            "ENTITY_DELETE_NOT_SUPPORTED",
            meta={
                "reason": "principal_table must be schema.table",
                "entity": principal_table,
                "principal_table": principal_table,
            },
        )
    fks = await conn.fetch(
        """
        SELECT
            ns_c.nspname          AS child_schema,
            rel_c.relname         AS child_table,
            con.confdeltype::text AS confdeltype,
            (
              SELECT array_agg(att.attname ORDER BY u.ord)
              FROM unnest(con.conkey) WITH ORDINALITY AS u(attnum, ord)
              JOIN pg_attribute att ON att.attrelid = con.conrelid AND att.attnum = u.attnum
            )                     AS child_cols,
            (
              SELECT array_agg(att.attname ORDER BY u.ord)
              FROM unnest(con.confkey) WITH ORDINALITY AS u(attnum, ord)
              JOIN pg_attribute att ON att.attrelid = con.confrelid AND att.attnum = u.attnum
            )                     AS parent_cols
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
    roots: list[CascadeNode] = []
    for fk in fks:
        if pk_column not in fk["parent_cols"]:
            continue
        child_col = fk["child_cols"][fk["parent_cols"].index(pk_column)]
        count = await conn.fetchval(
            ident_sql(
                "SELECT count(*) FROM {t} WHERE {c} = ANY($1::uuid[])",
                t=(fk["child_schema"], fk["child_table"]),
                c=child_col,
            ),
            pk_values,
        )
        roots.append(
            CascadeNode(
                f"{fk['child_schema']}.{fk['child_table']}",
                f"entity.{fk['child_table']}.title_plural",
                _KIND_BY_CONFDELTYPE.get(fk["confdeltype"], "blocker"),
                count,
            )
        )
    for (schema, table), sql in _HISTORY_COUNTS.items():
        try:
            async with conn.transaction():
                count = await conn.fetchval(sql, pk_values)
        except Exception:
            count = 0
        if count:
            roots.append(
                CascadeNode(
                    f"{schema}.{table}", f"entity.{table}.title_plural", "history_preserved", count
                )
            )
    totals = dict.fromkeys(_TOTAL_BY_KIND.values(), 0)
    for node in roots:
        totals[_TOTAL_BY_KIND[node.kind]] += node.row_count
    return roots, totals
