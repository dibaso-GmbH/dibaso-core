"""Security context of an MCP tool call: bearer token and locale come from the HTTP request."""

import uuid

import pytest
from mcp.server.context import ServerRequestContext
from mcp_server.main import _ctx_security
from starlette.requests import Request


class _Ctx:
    def __init__(self, headers: dict[str, str] | None = None):
        self.request_context = None
        if headers is not None:
            request = Request(
                {"type": "http", "headers": [(k.encode(), v.encode()) for k, v in headers.items()]}
            )
            self.request_context = ServerRequestContext(
                session=None,
                lifespan_context=None,
                protocol_version="2025-11-25",
                method="tools/call",
                request_id=1,
                request=request,
            )


@pytest.fixture
def keycloak(monkeypatch):
    async def _claims(token, _cfg):
        return {"sub": token, "tenant_id": str(uuid.uuid4())}

    monkeypatch.setenv("DIBASO_AUTH_MODE", "keycloak")
    monkeypatch.setattr("dibaso_common.security.deps.decode_and_verify_jwt", _claims)


async def test_ctx_security_uses_dev_context_without_token(monkeypatch) -> None:
    tenant_id = uuid.uuid4()
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", str(tenant_id))
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_user,extension_admin")

    sec = await _ctx_security(_Ctx(), access_token=None)

    assert sec.tenant_id == tenant_id
    assert sec.has_any_role("extension_admin")


@pytest.mark.parametrize(
    ("headers", "subject"),
    [({"authorization": "Bearer header-token"}, "header-token"), ({}, "arg-token")],
)
async def test_ctx_security_prefers_http_bearer_over_access_token(
    keycloak, headers, subject
) -> None:
    sec = await _ctx_security(_Ctx(headers), access_token="arg-token")
    assert sec.subject == subject


async def test_ctx_security_reads_locale_from_http_request(keycloak) -> None:
    sec = await _ctx_security(
        _Ctx({"authorization": "Bearer t", "accept-language": "de-DE"}), access_token=None
    )
    assert sec.locale == "de-DE"
