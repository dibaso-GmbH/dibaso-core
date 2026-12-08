"""Omnibar service: dispatches a query to per-entity resolvers (first non-None result wins, else a generic search intent) and logs every command to ``ui.omnibar_command_log``."""

import json
import logging
from collections.abc import Awaitable, Callable
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext

log = logging.getLogger("dibaso.ui_runtime.omnibar")

Resolver = Callable[
    [asyncpg.Connection, SecurityContext, str, str, bool], Awaitable[dict[str, Any] | None]
]

_CREATE_VERBS = ("create", " new ", "add ", "register", "insert ")
_EDIT_VERBS = ("edit", "change", "modify", "update", "patch ", "rename")
_LIST_HINTS = ("list", "all ", "every ", "overview")


class OmnibarService:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool
        self._resolvers: dict[str, Resolver] = {}

    def register(self, entity: str, resolver: Resolver) -> None:
        """Register a resolver; re-registering an entity replaces it and moves it last."""
        self._resolvers.pop(entity, None)
        self._resolvers[entity] = resolver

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
            total = await conn.fetchval(
                "SELECT count(*)::int FROM ui.omnibar_command_log WHERE visible_in_ui = true"
            )
        return {"rows": [dict(r) for r in rows], "total": total, "limit": limit, "offset": offset}

    @log_call("clear_history")
    async def clear_history(self, ctx: SecurityContext) -> int:
        async with rls_connection(self._pool, ctx) as conn:
            status = await conn.execute(
                "UPDATE ui.omnibar_command_log SET visible_in_ui = false WHERE visible_in_ui = true"
            )
        return int(status.split()[-1])

    @log_call("resolve")
    async def resolve(self, ctx: SecurityContext, query: str) -> dict[str, Any]:
        q = query.strip()
        q_lower = q.lower()
        mode = self._classify_mode(q_lower)
        wants_list = self._classify_wants_list(q_lower)
        async with rls_connection(self._pool, ctx) as conn:
            for entity, resolver in self._resolvers.items():
                try:
                    async with conn.transaction():
                        result = await resolver(conn, ctx, q, mode, wants_list)
                except Exception:
                    log.exception("omnibar resolver failed for entity=%s query=%r", entity, q)
                    continue
                if result is not None:
                    await self._log_command(
                        conn,
                        ctx,
                        q,
                        {"mode": mode, "intent": result.get("intent"), "entity": entity},
                        result.get("alternatives") or [],
                    )
                    return result
            await self._log_command(conn, ctx, q, {"mode": mode, "intent": "search"}, [])
        return {"intent": "search", "mode": mode, "confidence": 0.5, "alternatives": []}

    @staticmethod
    async def _log_command(
        conn: asyncpg.Connection,
        ctx: SecurityContext,
        query: str,
        parameters: dict[str, Any],
        references: list[dict[str, Any]],
    ) -> None:
        await conn.execute(
            """
            INSERT INTO ui.omnibar_command_log
                (tenant_id, principal_id, principal_name,
                 original_query, query_parameters, query_response_references)
            VALUES (auth.current_tenant_id(), auth.current_principal_id(), $1,
                    $2, $3::jsonb, $4::jsonb)
            """,
            ctx.claims.get("preferred_username") or ctx.claims.get("name") or str(ctx.principal_id),
            query,
            json.dumps(parameters),
            json.dumps(references),
        )

    @staticmethod
    def _classify_mode(q_lower: str) -> str:
        if any(v in f" {q_lower} " for v in _CREATE_VERBS):
            return "create"
        if any(v in q_lower for v in _EDIT_VERBS):
            return "edit"
        return "view"

    @staticmethod
    def _classify_wants_list(q_lower: str) -> bool:
        return any(h in q_lower for h in _LIST_HINTS)
