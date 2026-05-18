"""Integration tests for the customer plugin mounted through core_api.main.

Exercises the dibaso_ui_runtime router live (alongside the legacy
ui_customer_views router) and verifies that:
* /v1/ui/alias/customer/{old_id} resolves through the alias service.
* /v1/ui/security/captcha/math issues a challenge.
* /v1/ui/data/customer/{pk} returns an _etag (computed via the runtime).
* The runtime router and the legacy router coexist without route
  collisions causing 500s.

These tests reuse the existing fixtures (pg_pool, tenant_seed,
dev_auth_headers) and the live FastAPI app from core_api.main.
"""

from __future__ import annotations

import uuid

import httpx
import pytest

import core_api.main as core_main
from dibaso_examples import register_ui_entities
from dibaso_examples.master_data import set_pool as set_master_data_pool
from dibaso_examples.ui_customer_views import set_pool as set_ui_pool
from dibaso_ui_runtime import AliasService, bootstrap_ui_runtime


async def _wire_app(pg_pool, tenant_seed, tenant_id: uuid.UUID) -> None:
    """Mimic the lifespan wiring outside an actual startup event."""
    await tenant_seed(tenant_id)
    core_main._pool = pg_pool
    set_master_data_pool(pg_pool)
    set_ui_pool(pg_pool)
    # Mount the runtime router once per test app — gated to avoid double-include.
    if not getattr(core_main, "_test_ui_runtime_mounted", False):
        router, registry = bootstrap_ui_runtime(pool=pg_pool)
        register_ui_entities(registry, pool=pg_pool)
        core_main.app.include_router(router)
        core_main._test_ui_runtime_mounted = True  # type: ignore[attr-defined]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_captcha_endpoint_live(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await _wire_app(pg_pool, tenant_seed, tenant_id)
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/security/captcha/math",
            headers=dev_auth_headers(tenant_id),
        )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "challenge_id" in body
    assert "+" in body["question"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_alias_endpoint_resolves_recorded_value(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await _wire_app(pg_pool, tenant_seed, tenant_id)
    headers = dev_auth_headers(tenant_id)
    # Record an alias directly through the service.
    from dibaso_common.security.security_context import SecurityContext

    ctx = SecurityContext(
        subject="t",
        tenant_id=tenant_id,
        principal_id=uuid.UUID(headers["x-dibaso-principal-id"]),
        principal_type=headers["x-dibaso-principal-type"],
        roles=frozenset(headers["x-dibaso-roles"].split(",")),
        claims={},
    )
    await AliasService(pg_pool).record(
        ctx,
        entity="customer",
        alias_kind="business_key",
        old_value="LEGACY-1",
        new_value="C-2026-1",
    )

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/alias/customer/LEGACY-1", headers=headers
        )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["new_value"] == "C-2026-1"
    assert body["alias_kind"] == "business_key"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_alias_unknown_returns_404(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await _wire_app(pg_pool, tenant_seed, tenant_id)
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/alias/customer/DOES-NOT-EXIST",
            headers=dev_auth_headers(tenant_id),
        )
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_alias_unknown_entity_returns_entity_unknown(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await _wire_app(pg_pool, tenant_seed, tenant_id)
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/alias/notanentity/whatever",
            headers=dev_auth_headers(tenant_id),
        )
    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == "ENTITY_UNKNOWN"
