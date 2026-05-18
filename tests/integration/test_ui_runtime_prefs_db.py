"""Integration tests for PreferencesService sparse-override semantics.

Verifies DR02 end-to-end against a real Postgres:
* PUT with an override stores ONLY the diff vs defaults.
* PUT with payload equal to defaults DELETES the row (no empty {}).
* DELETE always removes the row.
* GET merges the stored diff back onto defaults and reports meta.
"""

from __future__ import annotations

import json
import uuid

import pytest

from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import PreferencesService


def _ctx_from_headers(tenant_id: uuid.UUID, headers: dict[str, str]) -> SecurityContext:
    return SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=uuid.UUID(headers["x-dibaso-principal-id"]),
        principal_type=headers["x-dibaso-principal-type"],
        roles=frozenset(headers["x-dibaso-roles"].split(",")),
        claims={},
    )


_DEFAULTS = {
    "visibleColumns": ["a", "b", "c"],
    "pinnedColumns": [],
    "sort": [],
    "expandedSections": [],
}


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prefs_put_stores_only_diff(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
    ctx = _ctx_from_headers(tenant_id, headers)

    svc = PreferencesService(pg_pool)

    payload = dict(_DEFAULTS)
    payload["visibleColumns"] = ["a"]  # override
    result = await svc.put(ctx, "demo", "default", payload, _DEFAULTS)
    assert result["preferences"]["visibleColumns"] == ["a"]
    assert result["meta"]["hasOverride"] is True

    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "SELECT set_config('app.principal_id', $1, true)",
            headers["x-dibaso-principal-id"],
        )
        row = await conn.fetchrow(
            """
            SELECT payload
            FROM ui.user_view_preference
            WHERE entity_key = 'demo' AND view_key = 'default'
            """
        )
    finally:
        await pg_pool.release(conn)
    assert row is not None
    stored = row["payload"] if isinstance(row["payload"], dict) else json.loads(row["payload"])
    assert stored == {"visibleColumns": ["a"]}


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prefs_put_deletes_row_when_payload_equals_defaults(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
    ctx = _ctx_from_headers(tenant_id, headers)
    svc = PreferencesService(pg_pool)

    # First override, then reset to defaults via PUT.
    over = dict(_DEFAULTS)
    over["visibleColumns"] = ["a"]
    await svc.put(ctx, "demo", "default", over, _DEFAULTS)
    result = await svc.put(ctx, "demo", "default", dict(_DEFAULTS), _DEFAULTS)
    assert result["meta"]["hasOverride"] is False

    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "SELECT set_config('app.principal_id', $1, true)",
            headers["x-dibaso-principal-id"],
        )
        row = await conn.fetchrow(
            """
            SELECT 1
            FROM ui.user_view_preference
            WHERE entity_key = 'demo' AND view_key = 'default'
            """
        )
    finally:
        await pg_pool.release(conn)
    assert row is None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prefs_delete_removes_row(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
    ctx = _ctx_from_headers(tenant_id, headers)
    svc = PreferencesService(pg_pool)

    over = dict(_DEFAULTS)
    over["visibleColumns"] = ["a"]
    await svc.put(ctx, "demo", "default", over, _DEFAULTS)
    await svc.delete(ctx, "demo", "default")

    result = await svc.get(ctx, "demo", "default", _DEFAULTS)
    assert result["preferences"] == _DEFAULTS
    assert result["meta"]["hasOverride"] is False


@pytest.mark.integration
@pytest.mark.asyncio
async def test_prefs_invalid_payload_raises(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
    ctx = _ctx_from_headers(tenant_id, headers)
    svc = PreferencesService(pg_pool)
    from dibaso_common.errors import AppError

    with pytest.raises(AppError) as exc:
        await svc.put(ctx, "demo", "default", "not-a-dict", _DEFAULTS)  # type: ignore[arg-type]
    assert exc.value.code == "PREFS_PAYLOAD_INVALID"
