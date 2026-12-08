"""Integration tests for the customer plugin mounted through core_api.main.mount_ui_runtime.

Exercises the dibaso_ui_runtime router live and verifies that:
* /v1/ui/alias/customer/{old_id} resolves through the alias service.
* /v1/ui/security/captcha/math issues a challenge.
* unknown aliases and entities return their error codes.
"""

from __future__ import annotations

import uuid

import httpx
import pytest
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import AliasService


async def _get(app, path: str, headers: dict[str, str]) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.get(path, headers=headers)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_captcha_endpoint_live(ui_app, tenant_seed, dev_auth_headers) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    resp = await _get(ui_app, "/v1/ui/security/captcha/math", dev_auth_headers(tenant_id))

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "challenge_id" in body
    assert "+" in body["question"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_alias_endpoint_resolves_recorded_value(
    ui_app, pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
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

    resp = await _get(ui_app, "/v1/ui/alias/customer/LEGACY-1", headers)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["new_value"] == "C-2026-1"
    assert body["alias_kind"] == "business_key"


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("path", "code"),
    [
        ("/v1/ui/alias/customer/DOES-NOT-EXIST", "NOT_FOUND"),
        ("/v1/ui/alias/notanentity/whatever", "ENTITY_UNKNOWN"),
    ],
)
async def test_runtime_alias_unknown_returns_404(
    ui_app, tenant_seed, dev_auth_headers, path, code
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    resp = await _get(ui_app, path, dev_auth_headers(tenant_id))

    assert resp.status_code == 404
    assert resp.json()["error"]["code"] == code
