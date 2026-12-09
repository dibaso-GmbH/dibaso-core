"""/v1/session reflects the dev-auth principal, tenancy, roles and scopes."""

import httpx
import pytest
from core_api.main import app

TENANT_A = "00000000-0000-0000-0000-000000000001"
TENANT_B = "00000000-0000-0000-0000-000000000002"


@pytest.mark.asyncio
async def test_session_endpoint(monkeypatch) -> None:
    for key, value in {
        "DIBASO_AUTH_MODE": "dev",
        "DIBASO_DEV_TENANT_ID": TENANT_A,
        "DIBASO_DEV_PRINCIPAL_ID": "00000000-0000-0000-0000-000000000010",
        "DIBASO_DEV_TENANT_GROUP_ID": "00000000-0000-0000-0000-000000000099",
        "DIBASO_DEV_TENANT_IDS": f"{TENANT_A},{TENANT_B}",
        "DIBASO_DEV_SCOPES": "openid profile dibaso:write",
        "DIBASO_DEV_ROLES": "tenant_user,extension_admin",
    }.items():
        monkeypatch.setenv(key, value)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        res = await client.get("/v1/session")

    assert res.status_code == 200
    body = res.json()
    assert body["principal"]["principalId"] == "00000000-0000-0000-0000-000000000010"
    assert body["tenancy"]["tenantId"] == TENANT_A
    assert body["tenancy"]["tenantGroupId"] == "00000000-0000-0000-0000-000000000099"
    assert body["tenancy"]["tenantIds"] == [TENANT_A, TENANT_B]
    assert "extension_admin" in body["roles"]
    assert "dibaso:write" in body["scopes"]
