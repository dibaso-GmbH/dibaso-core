from __future__ import annotations

import os
import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(ROOT / "apps" / "core_api" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_composition" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")
os.environ.setdefault("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
os.environ.setdefault("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")
os.environ.setdefault("DIBASO_DEV_TENANT_GROUP_ID", "00000000-0000-0000-0000-000000000099")
os.environ.setdefault(
    "DIBASO_DEV_TENANT_IDS",
    "00000000-0000-0000-0000-000000000001,00000000-0000-0000-0000-000000000002",
)
os.environ.setdefault("DIBASO_DEV_SCOPES", "openid profile dibaso:write")
os.environ.setdefault("DIBASO_DEV_ROLES", "tenant_user,extension_admin")

from core_api.main import app


@pytest.mark.asyncio
async def test_session_endpoint() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        res = await client.get("/v1/session")

    assert res.status_code == 200
    body = res.json()
    assert body["principal"]["principalId"] == "00000000-0000-0000-0000-000000000010"
    assert body["tenancy"]["tenantId"] == "00000000-0000-0000-0000-000000000001"
    assert body["tenancy"]["tenantGroupId"] == "00000000-0000-0000-0000-000000000099"
    assert body["tenancy"]["tenantIds"] == [
        "00000000-0000-0000-0000-000000000001",
        "00000000-0000-0000-0000-000000000002",
    ]
    assert "extension_admin" in body["roles"]
    assert "dibaso:write" in body["scopes"]
