"""Sparse-override user preferences service.

Storage model: ``ui.user_view_preference.payload`` holds ONLY the diff
between the role-profile default and the user's override. An empty diff
means the row is deleted (so DB never holds empty ``{}`` rows after
reset). The runtime always returns the *effective* (merged) preferences
to the client.

See _devel/010_execution_plan.yaml DR02.
"""

from __future__ import annotations

from dibaso_common.observability import log_call

import json
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext

__all__ = [
    "compute_sparse_diff",
    "merge_with_defaults",
    "PreferencesService",
]


def compute_sparse_diff(
    payload: dict[str, Any], defaults: dict[str, Any]
) -> dict[str, Any]:
    """Return the keys/values from *payload* that differ from *defaults*.

    Top-level comparison only. Containers (lists, dicts) are compared by
    value equality.
    """
    diff: dict[str, Any] = {}
    for key, value in payload.items():
        if defaults.get(key) != value:
            diff[key] = value
    return diff


def merge_with_defaults(
    diff: dict[str, Any], defaults: dict[str, Any]
) -> dict[str, Any]:
    merged = dict(defaults)
    merged.update(diff)
    return merged


class PreferencesService:
    """CRUD wrapper around ``ui.user_view_preference``."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    @log_call("get")
    async def get(
        self,
        ctx: SecurityContext,
        entity: str,
        view_key: str,
        defaults: dict[str, Any],
    ) -> dict[str, Any]:
        async with rls_connection(self._pool, ctx) as conn:
            row = await conn.fetchrow(
                """
                SELECT payload FROM ui.user_view_preference
                WHERE entity_key = $1 AND view_key = $2
                """,
                entity,
                view_key,
            )
        diff = (row and json.loads(row["payload"])) or {}
        if not isinstance(diff, dict):
            diff = {}
        return {
            "preferences": merge_with_defaults(diff, defaults),
            "meta": {"hasOverride": bool(diff), "source": "user" if diff else "defaults"},
        }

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
            if not diff:
                await conn.execute(
                    """
                    DELETE FROM ui.user_view_preference
                    WHERE entity_key = $1 AND view_key = $2
                    """,
                    entity,
                    view_key,
                )
            else:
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
        return {
            "preferences": merge_with_defaults(diff, defaults),
            "meta": {"hasOverride": bool(diff), "source": "user" if diff else "defaults"},
        }

    @log_call("delete")
    async def delete(
        self,
        ctx: SecurityContext,
        entity: str,
        view_key: str,
    ) -> None:
        async with rls_connection(self._pool, ctx) as conn:
            await conn.execute(
                """
                DELETE FROM ui.user_view_preference
                WHERE entity_key = $1 AND view_key = $2
                """,
                entity,
                view_key,
            )
