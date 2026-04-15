"""Contract compliance tests — validate mock responses match contract DTOs."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from enterprise_core_mock import app
from dibaso_enterprise_core_contracts import (
    CapabilityName,
    CapabilitySet,
    DocumentIngestRequest,
    DocumentIngestResponse,
    EvidenceResponse,
    HealthResponse,
    SearchRequest,
    SearchResponse,
    ServiceVersion,
    ErrorEnvelope,
)


@pytest.fixture
def client():
    return TestClient(app)


class TestHealthContract:
    def test_health_response_shape(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        health = HealthResponse.model_validate(resp.json())
        assert health.status == "ok"
        assert health.service == "enterprise-core-mock"


class TestVersionContract:
    def test_version_response_shape(self, client):
        resp = client.get("/version")
        assert resp.status_code == 200
        version = ServiceVersion.model_validate(resp.json())
        assert version.service == "enterprise-core-mock"
        assert version.version is not None


class TestCapabilitiesContract:
    def test_capabilities_response_shape(self, client):
        resp = client.get("/v1/capabilities")
        assert resp.status_code == 200
        caps = CapabilitySet.model_validate(resp.json())
        assert CapabilityName.SEARCH in caps.capabilities
        assert CapabilityName.INGEST in caps.capabilities
        assert CapabilityName.EVIDENCE in caps.capabilities


class TestSearchContract:
    def test_search_response_shape(self, client):
        resp = client.post("/v1/search", json={"query": "customer", "max_results": 5})
        assert resp.status_code == 200
        search = SearchResponse.model_validate(resp.json())
        assert isinstance(search.results, list)
        assert search.query == "customer"
        assert search.total_count >= 0

    def test_search_with_results(self, client):
        resp = client.post("/v1/search", json={"query": "onboarding"})
        assert resp.status_code == 200
        search = SearchResponse.model_validate(resp.json())
        assert search.total_count > 0
        for result in search.results:
            assert result.document_id
            assert result.title
            assert result.score >= 0

    def test_search_empty_results(self, client):
        resp = client.post("/v1/search", json={"query": "nonexistent_xyz_12345"})
        assert resp.status_code == 200
        search = SearchResponse.model_validate(resp.json())
        assert search.total_count == 0
        assert search.results == []


class TestIngestContract:
    def test_ingest_response_shape(self, client):
        resp = client.post(
            "/v1/documents/ingest",
            json={"title": "Test Doc", "content": "Test content"},
        )
        assert resp.status_code == 200
        ingest = DocumentIngestResponse.model_validate(resp.json())
        assert ingest.document_id
        assert ingest.status == "accepted"


class TestEvidenceContract:
    def test_evidence_response_shape(self, client):
        resp = client.get("/v1/evidence/doc-001")
        assert resp.status_code == 200
        evidence = EvidenceResponse.model_validate(resp.json())
        assert evidence.document_id == "doc-001"
        assert isinstance(evidence.items, list)
        assert len(evidence.items) > 0
        for item in evidence.items:
            assert item.evidence_id
            assert item.document_id == "doc-001"

    def test_evidence_not_found(self, client):
        resp = client.get("/v1/evidence/doc-nonexistent")
        assert resp.status_code == 404


class TestErrorModes:
    def test_unavailable_mode(self, client):
        resp = client.get("/v1/capabilities", headers={"X-Mock-Error-Mode": "unavailable"})
        assert resp.status_code == 503

    def test_capability_denied_mode(self, client):
        resp = client.get("/v1/capabilities", headers={"X-Mock-Error-Mode": "capability_denied"})
        assert resp.status_code == 403
