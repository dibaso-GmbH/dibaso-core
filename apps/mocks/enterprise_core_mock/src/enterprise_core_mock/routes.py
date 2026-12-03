"""Enterprise Core mock — FastAPI routes."""

from __future__ import annotations

import asyncio
import logging

import httpx
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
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
)
from fastapi import APIRouter, Header
from pydantic import BaseModel, Field

from .context_builder import build_context
from .prompts import (
    RAG_SYSTEM_PROMPT,
    REFINE_SYSTEM_PROMPT,
    build_refine_user_prompt,
    build_user_prompt,
)
from .seed import get_evidence, ingest_document, search_documents
from .vllm_rag_client import VllmRagClient

log = logging.getLogger("enterprise_core_mock.routes")

router = APIRouter()


async def _check_error_mode(error_mode: str | None) -> None:
    """Simulate error conditions based on header."""
    if error_mode == "timeout":
        await asyncio.sleep(30)
    elif error_mode == "unavailable":
        raise AppError("EC_SERVICE_UNAVAILABLE", meta={"reason": "simulated"})
    elif error_mode == "capability_denied":
        raise AppError("EC_CAPABILITY_DENIED", meta={"reason": "simulated"})


@router.get("/health")
@log_call("health")
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service="enterprise-core-mock", version="0.1.0")


@router.get("/version")
@log_call("version")
async def version() -> ServiceVersion:
    return ServiceVersion(service="enterprise-core-mock", version="0.1.0", build="local")


@router.get("/v1/capabilities")
@log_call("capabilities")
async def capabilities(
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> CapabilitySet:
    await _check_error_mode(x_mock_error_mode)
    return CapabilitySet(
        capabilities=[
            CapabilityName.SEARCH,
            CapabilityName.INGEST,
            CapabilityName.EVIDENCE,
            CapabilityName.SEMANTIC_SEARCH,
        ],
        version="0.2.0",
    )


@router.post("/v1/search")
@log_call("search")
async def search(
    request: SearchRequest,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> SearchResponse:
    await _check_error_mode(x_mock_error_mode)
    return search_documents(request.query, request.max_results)


@router.post("/v1/documents/ingest")
@log_call("ingest")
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
@log_call("evidence")
async def evidence(
    document_id: str,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
) -> EvidenceResponse:
    await _check_error_mode(x_mock_error_mode)
    result = get_evidence(document_id)
    if result is None:
        raise AppError("EC_DOCUMENT_NOT_FOUND", meta={"document_id": document_id})
    return result


# ── RAG (vLLM-backed) ─────────────────────────────────────────────────


class RagAnswerRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    max_records: int = Field(default=20, ge=1, le=100)
    max_tokens: int = Field(default=512, ge=16, le=4096)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)


class RagAnswerResponse(BaseModel):
    answer: str
    intent: str
    used_party_ids: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    insufficient: bool = False
    raw_text: str
    model: str
    context_records: int = 0
    schema_tables: int = 0


class RagRefineRequest(BaseModel):
    query: str = Field(min_length=1, max_length=500)


class RagRefineResponse(BaseModel):
    refined_query: str
    rationale: str
    model: str


def _resolve_tenant(header_value: str | None) -> str | None:
    """The mock accepts an X-Tenant-Id header (sent by callers) so
    that DB queries can be RLS-scoped."""
    if header_value is None or not header_value.strip():
        return None
    return header_value.strip()


@router.post("/v1/rag/answer", response_model=RagAnswerResponse)
@log_call("rag_answer")
async def rag_answer(
    request: RagAnswerRequest,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
    x_tenant_id: str | None = Header(None, alias="X-Tenant-Id"),
) -> RagAnswerResponse:
    await _check_error_mode(x_mock_error_mode)

    tenant_id = _resolve_tenant(x_tenant_id)
    bundle = await build_context(
        query=request.query, tenant_id=tenant_id, max_records=request.max_records
    )
    context_text = bundle.to_prompt_text(max_records=request.max_records)

    client = VllmRagClient()
    try:
        result = await client.complete(
            system=RAG_SYSTEM_PROMPT,
            user=build_user_prompt(query=request.query, context_text=context_text),
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
    except (httpx.HTTPError, RuntimeError) as exc:
        log.warning(
            "rag_vllm_failed", extra={"event": "rag_vllm_failed", "payload": {"error": str(exc)}}
        )
        raise AppError(
            "EC_SERVICE_UNAVAILABLE",
            meta={"detail": "vllm_unreachable", "provider_error": str(exc)[:200]},
        ) from exc

    parsed = result.parsed or {}
    return RagAnswerResponse(
        answer=str(parsed.get("answer", result.raw_text[:300])),
        intent=str(parsed.get("intent", "unknown")),
        used_party_ids=[str(p) for p in (parsed.get("used_party_ids") or [])],
        confidence=float(parsed.get("confidence", 0.0) or 0.0),
        insufficient=bool(parsed.get("insufficient", False)),
        raw_text=result.raw_text,
        model=result.model,
        context_records=len(bundle.customer_records),
        schema_tables=len(bundle.schema_summary),
    )


@router.post("/v1/rag/refine", response_model=RagRefineResponse)
@log_call("rag_refine")
async def rag_refine(
    request: RagRefineRequest,
    x_mock_error_mode: str | None = Header(None, alias="X-Mock-Error-Mode"),
    x_tenant_id: str | None = Header(None, alias="X-Tenant-Id"),
) -> RagRefineResponse:
    await _check_error_mode(x_mock_error_mode)

    tenant_id = _resolve_tenant(x_tenant_id)
    bundle = await build_context(query=request.query, tenant_id=tenant_id, max_records=0)
    schema_text = (
        "\n".join(
            f"- {t['table_name']}: {', '.join(c['column_name'] for c in t['columns'])}"
            for t in bundle.schema_summary
        )
        or "(no schema)"
    )

    client = VllmRagClient()
    try:
        result = await client.complete(
            system=REFINE_SYSTEM_PROMPT,
            user=build_refine_user_prompt(query=request.query, schema_summary_text=schema_text),
            max_tokens=128,
            temperature=0.0,
        )
    except (httpx.HTTPError, RuntimeError) as exc:
        log.warning(
            "refine_vllm_failed",
            extra={"event": "refine_vllm_failed", "payload": {"error": str(exc)}},
        )
        raise AppError(
            "EC_SERVICE_UNAVAILABLE",
            meta={"detail": "vllm_unreachable", "provider_error": str(exc)[:200]},
        ) from exc

    parsed = result.parsed or {}
    return RagRefineResponse(
        refined_query=str(parsed.get("refined_query", request.query)),
        rationale=str(parsed.get("rationale", "no_change")),
        model=result.model,
    )
