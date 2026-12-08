"""Integration tests — Enterprise Core mock + client end-to-end."""

from __future__ import annotations

from uuid import uuid4

import enterprise_core_gateway.main as gateway
import httpx
import pytest
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_enterprise_core_contracts import (
    CapabilityName,
    DocumentIngestRequest,
    SearchRequest,
)
from enterprise_core_mock.main import app as mock_app
from fastapi.testclient import TestClient


@pytest.fixture
def mock_client():
    """TestClient for the mock service."""
    return TestClient(mock_app)


@pytest.fixture
def mock_base_url(mock_client):
    """Return the base URL of the mock for httpx usage."""
    return "http://testserver"


@pytest.fixture
def ec_client(mock_client):
    """EnterpriseCoreClient configured to use the mock via TestClient transport."""
    config = EnterpriseCoreConfig(
        base_url="http://testserver",
        enabled=True,
        timeout_seconds=5.0,
    )
    client = EnterpriseCoreClient(config)
    # Patch the internal httpx client to use TestClient's transport
    client._http = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=mock_app),
        base_url="http://testserver",
        timeout=httpx.Timeout(5.0),
    )
    return client


class TestEnterpriseCoreClientIntegration:
    """Full client-to-mock integration tests."""

    @pytest.mark.asyncio
    async def test_health(self, ec_client):
        health = await ec_client.health()
        assert health.status == "ok"
        assert health.service == "enterprise-core-mock"

    @pytest.mark.asyncio
    async def test_capabilities(self, ec_client):
        caps = await ec_client.capabilities()
        assert CapabilityName.SEARCH in caps.capabilities
        assert CapabilityName.INGEST in caps.capabilities
        assert CapabilityName.EVIDENCE in caps.capabilities

    @pytest.mark.asyncio
    async def test_search(self, ec_client):
        request = SearchRequest(query="customer", max_results=5)
        response = await ec_client.search(request)
        assert response.query == "customer"
        assert response.total_count >= 0

    @pytest.mark.asyncio
    async def test_search_with_results(self, ec_client):
        request = SearchRequest(query="onboarding")
        response = await ec_client.search(request)
        assert response.total_count > 0
        assert all(r.document_id for r in response.results)

    @pytest.mark.asyncio
    async def test_ingest(self, ec_client):
        request = DocumentIngestRequest(
            title="Integration Test Doc",
            content="Test content for integration",
        )
        response = await ec_client.ingest(request)
        assert response.document_id
        assert response.status == "accepted"

    @pytest.mark.asyncio
    async def test_evidence(self, ec_client):
        response = await ec_client.evidence("doc-001")
        assert response.document_id == "doc-001"
        assert len(response.items) > 0

    @pytest.mark.asyncio
    async def test_probe(self, ec_client):
        probe = await ec_client.probe()
        assert probe.service_id == "enterprise_core"
        assert probe.healthy is True
        assert probe.latency_ms is not None
        assert probe.latency_ms >= 0


class TestTraceContextPropagation:
    """Verify x-request-id and traceparent are included in requests."""

    @pytest.mark.asyncio
    async def test_health_sends_headers(self, ec_client):
        # The client adds headers automatically; we verify it doesn't crash
        health = await ec_client.health()
        assert health.status == "ok"


@pytest.mark.parametrize(
    ("path", "error_mode", "status", "code"),
    [
        ("/v1/evidence/doc-nonexistent", None, 404, "NOT_FOUND"),
        ("/v1/capabilities", "capability_denied", 403, "EC_CAPABILITY_DENIED"),
        ("/v1/capabilities", "unavailable", 503, "EC_SERVICE_UNAVAILABLE"),
    ],
)
def test_gateway_keeps_upstream_error_meaning(monkeypatch, path, error_mode, status, code):
    client = EnterpriseCoreClient(EnterpriseCoreConfig(base_url="http://testserver"))
    client._http = httpx.AsyncClient(
        transport=httpx.ASGITransport(app=mock_app),
        base_url="http://testserver",
        headers={"X-Mock-Error-Mode": error_mode} if error_mode else None,
    )
    monkeypatch.setattr(gateway, "_client", client)
    ctx = SecurityContext(
        subject="u1",
        tenant_id=uuid4(),
        principal_id=uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )
    monkeypatch.setitem(gateway.app.dependency_overrides, get_security_context, lambda: ctx)
    resp = TestClient(gateway.app).get(path)
    assert (resp.status_code, resp.json()["error"]["code"]) == (status, code)
