"""Tenant settings routes (plan 200 P4): only declared keys, only their type, only tenant admins."""

import httpx
import pytest
from core_api.main import app

BASE = "/v1/tenant/settings"
KEY = "einvoice-inbound.allow_self_approval"


@pytest.fixture(autouse=True)
def _dev_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_admin")


async def _call(method: str, path: str, **kwargs) -> httpx.Response:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        return await client.request(method, path, **kwargs)


@pytest.mark.asyncio
async def test_extension_approval_has_no_self_approval_setting() -> None:
    response = await _call(
        "PUT", f"{BASE}/extension-approval.allow_self_approval", json={"value": True}
    )
    assert (response.status_code, response.json()["error"]["code"]) == (
        404,
        "TENANT_SETTING_NOT_FOUND",
    )


@pytest.mark.asyncio
async def test_value_must_have_the_declared_type() -> None:
    response = await _call("PUT", f"{BASE}/{KEY}", json={"value": "yes"})
    assert response.json()["error"]["code"] == "TENANT_SETTING_INVALID"


@pytest.mark.asyncio
async def test_only_tenant_admins_change_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_DEV_ROLES", "accounts_payable")
    response = await _call("PUT", f"{BASE}/{KEY}", json={"value": True})
    assert (response.status_code, response.json()["error"]["code"]) == (403, "AUTH_FORBIDDEN")
