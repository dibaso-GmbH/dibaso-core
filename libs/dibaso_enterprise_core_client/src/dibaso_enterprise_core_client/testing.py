"""Test helpers for Enterprise Core client."""

from __future__ import annotations


from unittest.mock import AsyncMock

from dibaso_enterprise_core_contracts import (
    CapabilityName,
    CapabilityProbeResponse,
    CapabilitySet,
    DocumentIngestResponse,
    EvidenceItem,
    EvidenceResponse,
    HealthResponse,
    SearchResponse,
    SearchResult,
)

from .client import EnterpriseCoreClient
from .config import EnterpriseCoreConfig


class FakeEnterpriseCoreResponses:
    """Canned responses for unit testing without the mock service."""

    @staticmethod
    def health() -> HealthResponse:
        return HealthResponse(status="ok", service="enterprise-core-mock", version="0.1.0")

    @staticmethod
    def capabilities() -> CapabilitySet:
        return CapabilitySet(
            capabilities=[
                CapabilityName.SEARCH,
                CapabilityName.INGEST,
                CapabilityName.EVIDENCE,
            ],
            version="0.1.0",
        )

    @staticmethod
    def search() -> SearchResponse:
        return SearchResponse(
            results=[
                SearchResult(
                    document_id="doc-001",
                    title="Sample Document",
                    snippet="This is a sample search result.",
                    score=0.95,
                )
            ],
            total_count=1,
            query="sample",
        )

    @staticmethod
    def ingest() -> DocumentIngestResponse:
        return DocumentIngestResponse(document_id="doc-new-001", status="accepted")

    @staticmethod
    def evidence() -> EvidenceResponse:
        return EvidenceResponse(
            document_id="doc-001",
            items=[
                EvidenceItem(
                    evidence_id="ev-001",
                    document_id="doc-001",
                    content="Sample evidence content.",
                    relevance_score=0.9,
                )
            ],
        )

    @staticmethod
    def probe() -> CapabilityProbeResponse:
        return CapabilityProbeResponse(
            service_id="enterprise_core",
            healthy=True,
            version="0.1.0",
            capabilities=[
                CapabilityName.SEARCH,
                CapabilityName.INGEST,
                CapabilityName.EVIDENCE,
            ],
            latency_ms=5.0,
        )


def mock_enterprise_core_client() -> EnterpriseCoreClient:
    """Create a mock EnterpriseCoreClient with canned responses for testing."""
    fake = FakeEnterpriseCoreResponses()
    config = EnterpriseCoreConfig(base_url="http://mock:8055", enabled=True)
    client = EnterpriseCoreClient(config)
    client.health = AsyncMock(return_value=fake.health())
    client.capabilities = AsyncMock(return_value=fake.capabilities())
    client.search = AsyncMock(return_value=fake.search())
    client.ingest = AsyncMock(return_value=fake.ingest())
    client.evidence = AsyncMock(return_value=fake.evidence())
    client.probe = AsyncMock(return_value=fake.probe())
    client.close = AsyncMock()
    return client
