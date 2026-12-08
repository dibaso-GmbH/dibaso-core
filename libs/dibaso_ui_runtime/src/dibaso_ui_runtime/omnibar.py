"""Generic omnibar service.

Framework-level home for the omnibar feature: owns the persistence
helper for ``ui.omnibar_command_log`` and dispatches
``/v1/ui/omnibar/resolve`` calls to a registry of per-entity resolvers
supplied by domain plugins. Reusable across any entity plugin that
exposes a resolver callable.

Resolver contract
-----------------
A resolver is an async callable with signature::

    @log_call("resolver")
    async def resolver(
        conn: asyncpg.Connection,
        ctx: SecurityContext,
        query: str,
        mode: Literal['create', 'edit', 'view'],
        wants_list: bool,
    ) -> dict[str, Any] | None

Return ``None`` to indicate "this resolver does not claim the query"
(the service then tries the next registered resolver, falling back to
a generic ``search`` intent if nothing matches).
"""

from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext

log = logging.getLogger("dibaso.ui_runtime.omnibar")

Resolver = Callable[
    ["asyncpg.Connection", SecurityContext, str, str, bool],
    Awaitable[dict[str, Any] | None],
]

__all__ = ["OmnibarService", "Resolver"]


@dataclass
class _Registration:
    entity: str
    resolver: Resolver


class OmnibarService:
    """Holds the asyncpg pool plus a per-entity resolver registry."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool
        self._resolvers: list[_Registration] = []

    # ── registration ────────────────────────────────────────────────
    def register(self, entity: str, resolver: Resolver) -> None:
        """Register (idempotently) a resolver for an entity."""
        self._resolvers = [r for r in self._resolvers if r.entity != entity]
        self._resolvers.append(_Registration(entity=entity, resolver=resolver))

    @property
    def registered_entities(self) -> tuple[str, ...]:
        return tuple(r.entity for r in self._resolvers)

    # ── persistence ─────────────────────────────────────────────────
    @log_call("log_command")
    async def log_command(
        self,
        conn: asyncpg.Connection,
        ctx: SecurityContext,
        *,
        original_query: str,
        refined_query: str | None = None,
        query_parameters: dict[str, Any] | None = None,
        response_references: list[dict[str, Any]] | None = None,
    ) -> str:
        """Append one row to ``ui.omnibar_command_log`` and return the log_id."""
        row = await conn.fetchrow(
            """
            INSERT INTO ui.omnibar_command_log
                (tenant_id, principal_id, principal_name,
                 original_query, refined_query,
                 query_parameters, query_response_references)
            VALUES (auth.current_tenant_id(), auth.current_principal_id(), $1,
                    $2, $3, $4::jsonb, $5::jsonb)
            RETURNING log_id::text
            """,
            ctx.claims.get("preferred_username") or ctx.claims.get("name") or str(ctx.principal_id),
            original_query,
            refined_query,
            json.dumps(query_parameters or {}),
            json.dumps(response_references or []),
        )
        return row["log_id"]

    # ── public service methods (called by router) ──────────────────
    @log_call("history")
    async def history(self, ctx: SecurityContext, *, limit: int, offset: int) -> dict[str, Any]:
        async with rls_connection(self._pool, ctx) as conn:
            rows = await conn.fetch(
                """
                SELECT log_id::text, created_at, original_query, refined_query,
                       query_parameters, query_response_references
                FROM ui.omnibar_command_log
                WHERE visible_in_ui = true
                ORDER BY created_at DESC
                LIMIT $1 OFFSET $2
                """,
                limit,
                offset,
            )
            total_row = await conn.fetchrow(
                "SELECT count(*)::int AS cnt FROM ui.omnibar_command_log WHERE visible_in_ui = true"
            )
        return {
            "rows": [dict(r) for r in rows],
            "total": total_row["cnt"] if total_row else 0,
            "limit": limit,
            "offset": offset,
        }

    @log_call("clear_history")
    async def clear_history(self, ctx: SecurityContext) -> int:
        async with rls_connection(self._pool, ctx) as conn:
            result = await conn.execute(
                "UPDATE ui.omnibar_command_log SET visible_in_ui = false WHERE visible_in_ui = true"
            )
        return int(result.split()[-1]) if result else 0

    @log_call("resolve")
    async def resolve(self, ctx: SecurityContext, query: str) -> dict[str, Any]:
        q = query.strip()
        q_lower = q.lower()
        mode = self._classify_mode(q_lower)
        wants_list = self._classify_wants_list(q_lower)
        async with rls_connection(self._pool, ctx) as conn:
            for reg in self._resolvers:
                try:
                    async with conn.transaction():
                        result = await reg.resolver(conn, ctx, q, mode, wants_list)
                except Exception:
                    log.exception(
                        "omnibar resolver failed for entity=%s query=%r",
                        reg.entity,
                        q,
                    )
                    continue
                if result is None:
                    continue
                await self.log_command(
                    conn,
                    ctx,
                    original_query=q,
                    query_parameters={
                        "mode": mode,
                        "intent": result.get("intent"),
                        "entity": reg.entity,
                    },
                    response_references=result.get("alternatives") or [],
                )
                return result
            # No resolver claimed the query — log + return generic search intent.
            await self.log_command(
                conn,
                ctx,
                original_query=q,
                query_parameters={"mode": mode, "intent": "search"},
            )
        return {"intent": "search", "mode": mode, "confidence": 0.5, "alternatives": []}

    # ── verb / list classification (pure functions, exposed for tests) ─
    @staticmethod
    def _classify_mode(q_lower: str) -> str:
        create_verbs = ("create", " new ", "add ", "register", "insert ")
        edit_verbs = ("edit", "change", "modify", "update", "patch ", "rename")
        if any(v in f" {q_lower} " for v in create_verbs) or q_lower.startswith(
            ("new ", "add ", "create ")
        ):
            return "create"
        if any(v in q_lower for v in edit_verbs):
            return "edit"
        return "view"

    @staticmethod
    def _classify_wants_list(q_lower: str) -> bool:
        list_hints = ("list", "all ", "every ", "overview")
        return any(h in q_lower for h in list_hints)
