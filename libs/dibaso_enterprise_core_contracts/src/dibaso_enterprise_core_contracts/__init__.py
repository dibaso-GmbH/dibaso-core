"""dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary."""

from __future__ import annotations


from enum import StrEnum

from pydantic import BaseModel, Field


# ── Enums ────────────────────────────────────────────────────────────


class CapabilityName(StrEnum):
    """Capabilities exposed by Enterprise Core."""

    SEARCH = "search"
    INGEST = "ingest"
    EVIDENCE = "evidence"
    SEMANTIC_SEARCH = "semantic_search"


class DegradationReason(StrEnum):
    """Reasons why a service may be degraded."""

    SERVICE_UNAVAILABLE = "service_unavailable"
    CAPABILITY_DENIED = "capability_denied"
    TIMEOUT = "timeout"
    AUTH_FAILURE = "auth_failure"
    DISABLED_BY_CONFIG = "disabled_by_config"


# ── Core models ──────────────────────────────────────────────────────


class ServiceVersion(BaseModel):
    """Version information from the external service."""

    service: str
    version: str
    build: str | None = None


class HealthResponse(BaseModel):
    """Health probe response shape."""

    status: str
    service: str
    version: str | None = None


class CapabilitySet(BaseModel):
    """Set of capabilities reported by the service."""

    capabilities: list[CapabilityName] = Field(default_factory=list)
    version: str | None = None


# ── Error models ─────────────────────────────────────────────────────


class ErrorEnvelope(BaseModel):
    """Standard error response envelope."""

    error: str
    code: str
    detail: str | None = None
    request_id: str | None = None
    trace_id: str | None = None


class EnterpriseCoreBoundaryError(Exception):
    """Base error for Enterprise Core boundary operations."""

    def __init__(self, code: str, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable


class ServiceUnavailableError(EnterpriseCoreBoundaryError):
    def __init__(self, message: str = "Enterprise Core service is unavailable") -> None:
        super().__init__("EC_SERVICE_UNAVAILABLE", message, retryable=True)


class CapabilityDeniedError(EnterpriseCoreBoundaryError):
    def __init__(self, capability: str, message: str | None = None) -> None:
        super().__init__(
            "EC_CAPABILITY_DENIED",
            message or f"Capability '{capability}' is not available",
        )
        self.capability = capability


class EnterpriseCoreTimeoutError(EnterpriseCoreBoundaryError):
    def __init__(self, message: str = "Enterprise Core request timed out") -> None:
        super().__init__("EC_TIMEOUT", message, retryable=True)


# ── Capability probe ─────────────────────────────────────────────────


class CapabilityProbeRequest(BaseModel):
    """Request to probe service capabilities."""

    service_id: str = "enterprise_core"


class CapabilityProbeResponse(BaseModel):
    """Response from a capability probe."""

    service_id: str
    healthy: bool
    version: str | None = None
    capabilities: list[CapabilityName] = Field(default_factory=list)
    latency_ms: float | None = None


# ── Search ───────────────────────────────────────────────────────────


class SearchRequest(BaseModel):
    """Search request to Enterprise Core."""

    query: str
    max_results: int = Field(default=10, ge=1, le=100)
    filters: dict[str, str] = Field(default_factory=dict)


class SearchResult(BaseModel):
    """Single search result item."""

    document_id: str
    title: str
    snippet: str
    score: float
    metadata: dict[str, str] = Field(default_factory=dict)


class SearchResponse(BaseModel):
    """Search response from Enterprise Core."""

    results: list[SearchResult] = Field(default_factory=list)
    total_count: int = 0
    query: str = ""


# ── Document ingestion ───────────────────────────────────────────────


class DocumentIngestRequest(BaseModel):
    """Document ingestion request."""

    title: str
    content: str
    content_type: str = "text/plain"
    metadata: dict[str, str] = Field(default_factory=dict)


class DocumentIngestResponse(BaseModel):
    """Document ingestion response."""

    document_id: str
    status: str = "accepted"


# ── Evidence ─────────────────────────────────────────────────────────


class EvidenceRequest(BaseModel):
    """Evidence retrieval request."""

    document_id: str


class EvidenceItem(BaseModel):
    """A single evidence item."""

    evidence_id: str
    document_id: str
    content: str
    relevance_score: float | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


class EvidenceResponse(BaseModel):
    """Evidence retrieval response."""

    document_id: str
    items: list[EvidenceItem] = Field(default_factory=list)
