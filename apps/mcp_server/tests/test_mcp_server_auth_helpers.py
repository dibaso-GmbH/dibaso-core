from __future__ import annotations

import uuid

import pytest

from mcp_server.main import _ctx_security, _try_extract_bearer_from_ctx


class _RequestContext:
    def __init__(self, *, headers=None, meta=None):
        self.headers = headers
        self.meta = meta


class _Context:
    def __init__(self, request_context=None):
        self.request_context = request_context


@pytest.mark.asyncio
async def test_ctx_security_uses_dev_context_when_access_token_missing(monkeypatch) -> None:
    tenant_id = uuid.uuid4()
    principal_id = uuid.uuid4()
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", str(tenant_id))
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", str(principal_id))
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_user,extension_admin")
    monkeypatch.setenv("DIBASO_DEV_SCOPES", "openid profile dibaso:write")

    ctx = await _ctx_security(_Context(), access_token=None)

    assert ctx.tenant_id == tenant_id
    assert ctx.principal_id == principal_id
    assert ctx.has_any_role("extension_admin")
    assert ctx.has_any_scope("dibaso:write")


@pytest.mark.asyncio
async def test_ctx_security_prefers_authorization_header_from_context(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000111")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000222")

    ctx = _Context(
        _RequestContext(
            meta={"headers": {"authorization": "Bearer header-token"}},
            headers={"authorization": "Bearer ignored-fallback"},
        )
    )

    sec = await _ctx_security(ctx, access_token="ignored-token")

    assert sec.subject == "dev"
    assert str(sec.tenant_id) == "00000000-0000-0000-0000-000000000111"
    assert _try_extract_bearer_from_ctx(ctx) == "Bearer header-token"


def test_try_extract_bearer_from_ctx_handles_missing_metadata() -> None:
    assert _try_extract_bearer_from_ctx(_Context()) is None
    assert _try_extract_bearer_from_ctx(_Context(_RequestContext(headers={}))) is None
