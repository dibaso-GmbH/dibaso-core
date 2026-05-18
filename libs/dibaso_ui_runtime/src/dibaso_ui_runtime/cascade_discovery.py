"""Cascade discovery for generic entity delete.

Discovers what depends on the row(s) targeted for deletion:

1. Real FK children via ``pg_constraint`` (with confdeltype partition into
   ``cascade`` / ``detach`` / ``blocker``).
2. Plugin-declared logical cascades (object-store files, derived caches, …).
3. Append-only history references — always reported as ``history_preserved``
   and NEVER mutated.

All counts are RLS-bound via ``rls_connection(pool, ctx)``.

P0 scaffold — real implementation lands in P1.
See ``_devel/022_delete_cascade_plan.yaml`` sections 7 + 8.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

__all__ = [
    "CascadeKind",
    "CascadeNode",
    "CascadeDeclaration",
    "discover_cascade",
]

CascadeKind = Literal["cascade", "detach", "blocker", "history_preserved"]


@dataclass(frozen=True)
class CascadeDeclaration:
    """Plugin-declared logical cascade (non-DB, e.g. object store).

    Counts are computed by the plugin via its own RLS-bound query.
    """

    entity_key: str
    table_name: str          # logical name; may not correspond to a real PG table
    label_key: str           # ui_messages key
    kind: CascadeKind
    count_callable: Any      # callable(ctx, pk_values) -> int


@dataclass
class CascadeNode:
    """One node in the cascade tree returned by discover_cascade."""

    entity_key: str
    table_name: str
    label_key: str
    kind: CascadeKind
    row_count: int
    children: list["CascadeNode"] = field(default_factory=list)
    sample: list[dict[str, Any]] | None = None


async def discover_cascade(
    *,
    ctx: Any,
    pool: Any,
    principal_table: str,
    pk_values: list[str],
    plugin_declarations: list[CascadeDeclaration] | None = None,
    history_tables: tuple[str, ...] = (
        "audit.event_log",
        "collab.notification_event",
        "workflow.biz_run_event",
    ),
    max_depth: int = 4,
) -> list[CascadeNode]:
    """Build the cascade tree for the given pk values.

    P0: not implemented. Returns NotImplementedError.
    """
    raise NotImplementedError(
        "discover_cascade is a P0 scaffold; implementation lands in P1"
    )
