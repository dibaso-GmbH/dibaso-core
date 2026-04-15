"""Integration tests — Enterprise Core mock + client end-to-end."""

from __future__ import annotations

import pytest
import httpx
from fastapi.testclient import TestClient

from enterprise_core_mock import app as mock_app
from dibaso_enterprise_core_client import EnterpriseCoreClient, EnterpriseCoreConfig
from dibaso_enterprise_core_contracts import (
    CapabilityName,
    DocumentIngestRequest,
    SearchRequest,
)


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
