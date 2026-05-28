"""ui.entity_identifier_alias CRUD + lookup.

Preserves old PK / business-key lookups after a rename without mutating
history tables (audit.event_log / collab.notification_event).
"""

from __future__ import annotations

from dibaso_common.observability import log_call

from typing import Literal

from dibaso_common.db.rls import rls_connection
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext

__all__ = ["AliasService", "AliasKind"]

AliasKind = Literal["pk", "business_key"]


class AliasService:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    @log_call("record")
    async def record(
        self,
        ctx: SecurityContext,
        *,
        entity: str,
        alias_kind: AliasKind,
        old_value: str,
        new_value: str,
    ) -> None:
        async with rls_connection(self._pool, ctx) as conn:
            await conn.execute(
                """
                INSERT INTO ui.entity_identifier_alias
                    (tenant_id, entity_key, alias_kind, old_value, new_value, created_by)
                VALUES (auth.current_tenant_id(), $1, $2, $3, $4, auth.current_principal_id())
                ON CONFLICT (tenant_id, entity_key, alias_kind, old_value)
                DO UPDATE SET new_value = EXCLUDED.new_value, created_at = now()
                """,
                entity,
                alias_kind,
                old_value,
                new_value,
            )

    @log_call("resolve")
    async def resolve(
        self,
        ctx: SecurityContext,
        *,
        entity: str,
        old_value: str,
    ) -> dict[str, str] | None:
        async with rls_connection(self._pool, ctx) as conn:
            row = await conn.fetchrow(
                """
                SELECT alias_kind, new_value FROM ui.entity_identifier_alias
                WHERE entity_key = $1 AND old_value = $2
                ORDER BY created_at DESC
                LIMIT 1
                """,
                entity,
                old_value,
            )
        if row is None:
            return None
        return {
            "entity": entity,
            "alias_kind": row["alias_kind"],
            "old_value": old_value,
            "new_value": row["new_value"],
        }
