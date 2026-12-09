"""Enterprise Core mock — contract routes on seed data and vLLM-backed RAG routes; `X-Mock-Error-Mode` simulates failures."""

import asyncio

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
from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel, Field

from .context_builder import build_context
from .prompts import RAG_SYSTEM_PROMPT, RAG_USER_PROMPT, REFINE_SYSTEM_PROMPT, REFINE_USER_PROMPT
from .seed import get_evidence, ingest_document, search_documents
from .vllm_rag_client import complete

_ERROR_MODES = {
    "unavailable": "EC_SERVICE_UNAVAILABLE",
    "capability_denied": "EC_CAPABILITY_DENIED",
}


async def _simulate_error_mode(mode: str | None = Header(None, alias="X-Mock-Error-Mode")) -> None:
    if mode == "timeout":
        await asyncio.sleep(30)
    elif mode in _ERROR_MODES:
        raise AppError(_ERROR_MODES[mode], meta={"reason": "simulated"})


def _tenant_id(x_tenant_id: str | None = Header(None, alias="X-Tenant-Id")) -> str | None:
    return (x_tenant_id or "").strip() or None


router = APIRouter()
simulated = APIRouter(dependencies=[Depends(_simulate_error_mode)])


@router.get("/health")
@log_call("health")
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service="enterprise-core-mock", version="0.1.0")


@router.get("/version")
@log_call("version")
async def version() -> ServiceVersion:
    return ServiceVersion(service="enterprise-core-mock", version="0.1.0", build="local")


@simulated.get("/v1/capabilities")
@log_call("capabilities")
async def capabilities() -> CapabilitySet:
    return CapabilitySet(capabilities=list(CapabilityName), version="0.2.0")


@simulated.post("/v1/search")
@log_call("search")
async def search(request: SearchRequest) -> SearchResponse:
    return search_documents(request.query, request.max_results)


@simulated.post("/v1/documents/ingest")
@log_call("ingest")
async def ingest(request: DocumentIngestRequest) -> DocumentIngestResponse:
    return ingest_document(request.title, request.content, request.content_type)


@simulated.get("/v1/evidence/{document_id}")
@log_call("evidence")
async def evidence(document_id: str) -> EvidenceResponse:
    return get_evidence(document_id)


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


@simulated.post("/v1/rag/answer")
@log_call("rag_answer")
async def rag_answer(
    request: RagAnswerRequest, tenant_id: str | None = Depends(_tenant_id)
) -> RagAnswerResponse:
    bundle = await build_context(
        query=request.query, tenant_id=tenant_id, max_records=request.max_records
    )
    result = await complete(
        system=RAG_SYSTEM_PROMPT,
        user=RAG_USER_PROMPT.format(query=request.query, context=bundle.to_prompt_text()),
        max_tokens=request.max_tokens,
        temperature=request.temperature,
    )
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


@simulated.post("/v1/rag/refine")
@log_call("rag_refine")
async def rag_refine(
    request: RagRefineRequest, tenant_id: str | None = Depends(_tenant_id)
) -> RagRefineResponse:
    bundle = await build_context(query=request.query, tenant_id=tenant_id, max_records=0)
    schema = "\n".join(
        f"- {t['table_name']}: {', '.join(c['column_name'] for c in t['columns'])}"
        for t in bundle.schema_summary
    )
    result = await complete(
        system=REFINE_SYSTEM_PROMPT,
        user=REFINE_USER_PROMPT.format(query=request.query, schema=schema or "(no schema)"),
        max_tokens=128,
        temperature=0.0,
    )
    parsed = result.parsed or {}
    return RagRefineResponse(
        refined_query=str(parsed.get("refined_query", request.query)),
        rationale=str(parsed.get("rationale", "no_change")),
        model=result.model,
    )


router.include_router(simulated)
