"""Enterprise Core mock — FastAPI routes."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Header, Request

from dibaso_common.errors import AppError
from dibaso_enterprise_core_contracts import (
    CapabilityName,
    CapabilitySet,
    DocumentIngestRequest,
    DocumentIngestResponse,
    ErrorEnvelope,
    EvidenceResponse,
    HealthResponse,
    SearchRequest,
    SearchResponse,
    ServiceVersion,
)

from .seed import get_evidence, ingest_document, search_documents

router = APIRouter()


async def _check_error_mode(error_mode: str | None) -> None:
    """Simulate error conditions based on header."""
    if error_mode == "timeout":
        await asyncio.sleep(30)
    elif error_mode == "unavailable":
        raise AppError("EC_SERVICE_UNAVAILABLE", "Mock is simulating unavailability")
    elif error_mode == "capability_denied":
        raise AppError("EC_CAPABILITY_DENIED", "Mock is simulating capability denial")


@router.get("/health")
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service="enterprise-core-mock", version="0.1.0")


@router.get("/version")
async def version() -> ServiceVersion:
    return ServiceVersion(service="enterprise-core-mock", version="0.1.0", build="local")


@router.get("/v1/capabilities")
async def capabilities(
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> CapabilitySet:
    await _check_error_mode(x_mock_error_mode)
    return CapabilitySet(
        capabilities=[
            CapabilityName.SEARCH,
            CapabilityName.INGEST,
            CapabilityName.EVIDENCE,
        ],
        version="0.1.0",
    )


@router.post("/v1/search")
async def search(
    request: SearchRequest,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> SearchResponse:
    await _check_error_mode(x_mock_error_mode)
    return search_documents(request.query, request.max_results)


@router.post("/v1/documents/ingest")
async def ingest(
    request: DocumentIngestRequest,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> DocumentIngestResponse:
    await _check_error_mode(x_mock_error_mode)
    return ingest_document(
        title=request.title,
        content=request.content,
        content_type=request.content_type,
        metadata=request.metadata,
    )


@router.get("/v1/evidence/{document_id}")
async def evidence(
    document_id: str,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> EvidenceResponse:
    await _check_error_mode(x_mock_error_mode)
    result = get_evidence(document_id)
    if result is None:
        raise AppError("EC_DOCUMENT_NOT_FOUND", meta={"document_id": document_id})
    return result
