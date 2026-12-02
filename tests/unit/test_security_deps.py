from __future__ import annotations

import uuid

import pytest
from dibaso_common.errors import AppError
from dibaso_common.security.deps import (
    _roles_from_claims,
    _scopes_from_claims,
    get_security_context,
    require_any_role,
)
from dibaso_common.security.security_context import SecurityContext
from starlette.requests import Request


@pytest.mark.asyncio
async def test_get_security_context_in_dev_mode_reads_extended_headers(monkeypatch) -> None:
    tenant_id = uuid.uuid4()
    tenant_group_id = uuid.uuid4()
    tenant_ids = [uuid.uuid4(), uuid.uuid4()]
    principal_id = uuid.uuid4()

    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    request = Request({"type": "http", "headers": []})
    ctx = await get_security_context(
        request,
        x_dibaso_tenant_id=str(tenant_id),
        x_dibaso_principal_id=str(principal_id),
        x_dibaso_principal_type="agent",
        x_dibaso_roles="tenant_user,extension_admin",
        x_dibaso_scopes="openid profile dibaso:write",
        x_dibaso_tenant_group_id=str(tenant_group_id),
        x_dibaso_tenant_ids=",".join(str(item) for item in tenant_ids),
    )

    assert ctx.tenant_id == tenant_id
    assert ctx.principal_id == principal_id
    assert ctx.principal_type == "AGENT"
    assert ctx.tenant_group_id == tenant_group_id
    assert ctx.tenant_ids == tuple(tenant_ids)
    assert ctx.has_any_role("extension_admin")
    assert ctx.has_any_scope("dibaso:write")


def test_roles_and_scopes_are_extracted_from_claims() -> None:
    claims = {
        "scope": "openid profile dibaso:read",
        "scp": ["dibaso:write"],
        "realm_access": {"roles": ["tenant_user"]},
        "resource_access": {
            "dibaso-local": {"roles": ["extension_admin"]},
            "other-client": {"roles": ["viewer"]},
        },
    }

    assert _scopes_from_claims(claims) == frozenset(
        {"openid", "profile", "dibaso:read", "dibaso:write"}
    )
    assert _roles_from_claims(claims, client_id="dibaso-local") == frozenset(
        {"tenant_user", "extension_admin", "dibaso-local:extension_admin", "other-client:viewer"}
    )


@pytest.mark.asyncio
async def test_require_any_role_rejects_missing_role() -> None:
    dep = require_any_role("extension_admin")
    ctx = SecurityContext(
        subject="dev",
        tenant_id=None,
        principal_id=None,
        principal_type="HUMAN",
        roles=frozenset({"tenant_user"}),
        claims={},
    )

    with pytest.raises(AppError) as exc_info:
        await dep(ctx)

    assert exc_info.value.code == "AUTH_FORBIDDEN"
    assert exc_info.value.meta["required_any"] == ["extension_admin"]
