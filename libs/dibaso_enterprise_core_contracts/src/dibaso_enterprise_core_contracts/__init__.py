"""dibaso_enterprise_core_contracts — Public typed contracts for Enterprise Core boundary."""

from enum import StrEnum

from pydantic import BaseModel, Field


class CapabilityName(StrEnum):
    SEARCH = "search"
    INGEST = "ingest"
    EVIDENCE = "evidence"
    SEMANTIC_SEARCH = "semantic_search"


class ServiceVersion(BaseModel):
    service: str
    version: str
    build: str | None = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str | None = None


class CapabilitySet(BaseModel):
    capabilities: list[CapabilityName] = Field(default_factory=list)
    version: str | None = None


class EnterpriseCoreBoundaryError(Exception):
    """Base error for Enterprise Core calls; `code` is an AppError code."""

    def __init__(self, code: str, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable


class ServiceUnavailableError(EnterpriseCoreBoundaryError):
    def __init__(self, message: str = "Enterprise Core service is unavailable") -> None:
        super().__init__("EC_SERVICE_UNAVAILABLE", message, retryable=True)


class CapabilityDeniedError(EnterpriseCoreBoundaryError):
    def __init__(self, capability: str) -> None:
        super().__init__("EC_CAPABILITY_DENIED", f"Capability '{capability}' is not available")
        self.capability = capability


class EnterpriseCoreTimeoutError(EnterpriseCoreBoundaryError):
    def __init__(self, message: str = "Enterprise Core request timed out") -> None:
        super().__init__("EC_TIMEOUT", message, retryable=True)


class EnterpriseCoreConnectionError(EnterpriseCoreBoundaryError):
    def __init__(self, message: str = "Failed to connect to Enterprise Core") -> None:
        super().__init__("EC_CONNECTION_ERROR", message, retryable=True)


class CapabilityProbeResponse(BaseModel):
    service_id: str
    healthy: bool
    version: str | None = None
    capabilities: list[CapabilityName] = Field(default_factory=list)
    latency_ms: float | None = None


class SearchRequest(BaseModel):
    query: str
    max_results: int = Field(default=10, ge=1, le=100)
    filters: dict[str, str] = Field(default_factory=dict)


class SearchResult(BaseModel):
    document_id: str
    title: str
    snippet: str
    score: float
    metadata: dict[str, str] = Field(default_factory=dict)


class SearchResponse(BaseModel):
    results: list[SearchResult] = Field(default_factory=list)
    total_count: int = 0
    query: str = ""


class DocumentIngestRequest(BaseModel):
    title: str
    content: str
    content_type: str = "text/plain"
    metadata: dict[str, str] = Field(default_factory=dict)


class DocumentIngestResponse(BaseModel):
    document_id: str
    status: str = "accepted"


class EvidenceItem(BaseModel):
    evidence_id: str
    document_id: str
    content: str
    relevance_score: float | None = None
    metadata: dict[str, str] = Field(default_factory=dict)


class EvidenceResponse(BaseModel):
    document_id: str
    items: list[EvidenceItem] = Field(default_factory=list)
