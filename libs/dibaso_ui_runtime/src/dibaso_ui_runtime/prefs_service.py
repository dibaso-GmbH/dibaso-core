"""Per-user view preferences, stored sparsely: ``ui.user_view_preference`` holds only the diff to the role-profile defaults and no row when there is none; reads return the merged result."""

import json
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext

_DELETE_SQL = "DELETE FROM ui.user_view_preference WHERE entity_key = $1 AND view_key = $2"


def compute_sparse_diff(payload: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in payload.items() if defaults.get(k) != v}


def merge_with_defaults(diff: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    return defaults | diff


def _effective(diff: dict[str, Any], defaults: dict[str, Any]) -> dict[str, Any]:
    return {
        "preferences": merge_with_defaults(diff, defaults),
        "meta": {"hasOverride": bool(diff), "source": "user" if diff else "defaults"},
    }


class PreferencesService:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    @log_call("get")
    async def get(
        self, ctx: SecurityContext, entity: str, view_key: str, defaults: dict[str, Any]
    ) -> dict[str, Any]:
        async with rls_connection(self._pool, ctx) as conn:
            payload = await conn.fetchval(
                "SELECT payload FROM ui.user_view_preference WHERE entity_key = $1 AND view_key = $2",
                entity,
                view_key,
            )
        diff = json.loads(payload) if payload else {}
        return _effective(diff if isinstance(diff, dict) else {}, defaults)

    @log_call("put")
    async def put(
        self,
        ctx: SecurityContext,
        entity: str,
        view_key: str,
        payload: dict[str, Any],
        defaults: dict[str, Any],
    ) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise AppError("PREFS_PAYLOAD_INVALID")
        diff = compute_sparse_diff(payload, defaults)
        async with rls_connection(self._pool, ctx) as conn:
            if diff:
                await conn.execute(
                    """
                    INSERT INTO ui.user_view_preference
                        (tenant_id, principal_id, entity_key, view_key, payload, updated_at)
                    VALUES (auth.current_tenant_id(), auth.current_principal_id(),
                            $1, $2, $3::jsonb, now())
                    ON CONFLICT (tenant_id, principal_id, entity_key, view_key)
                    DO UPDATE SET payload = EXCLUDED.payload, updated_at = now()
                    """,
                    entity,
                    view_key,
                    json.dumps(diff),
                )
            else:
                await conn.execute(_DELETE_SQL, entity, view_key)
        return _effective(diff, defaults)

    @log_call("delete")
    async def delete(self, ctx: SecurityContext, entity: str, view_key: str) -> None:
        async with rls_connection(self._pool, ctx) as conn:
            await conn.execute(_DELETE_SQL, entity, view_key)
