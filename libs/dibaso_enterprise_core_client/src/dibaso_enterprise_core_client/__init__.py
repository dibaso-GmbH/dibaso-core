"""dibaso_enterprise_core_client — Canonical typed client for Enterprise Core, with circuit breaker and trace propagation."""

import logging
import time

import httpx
from dibaso_ai_runtime.circuit import CircuitBreakerRegistry
from dibaso_common.observability import (
    build_traceparent,
    current_request_id,
    current_span_id,
    current_trace_id,
    log_call,
    record_ec_degradation,
    record_ec_probe,
    start_named_span,
)
from dibaso_common.settings import get_bool, get_float, get_int, get_setting
from dibaso_enterprise_core_contracts import (
    CapabilityDeniedError,
    CapabilityProbeResponse,
    CapabilitySet,
    DocumentIngestRequest,
    DocumentIngestResponse,
    EnterpriseCoreBoundaryError,
    EnterpriseCoreConnectionError,
    EnterpriseCoreTimeoutError,
    EvidenceResponse,
    HealthResponse,
    SearchRequest,
    SearchResponse,
    ServiceUnavailableError,
)
from pydantic import BaseModel

log = logging.getLogger("dibaso.enterprise_core.client")

_PROVIDER = "enterprise_core"
_MODEL = "default"


class EnterpriseCoreConfig(BaseModel):
    base_url: str = "http://localhost:8055"
    enabled: bool = True
    timeout_seconds: float = 10.0
    circuit_failure_threshold: int = 3
    circuit_open_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> EnterpriseCoreConfig:
        return cls(
            base_url=get_setting("DIBASO_ENTERPRISE_CORE_BASE_URL", "http://localhost:8055"),
            enabled=get_bool("DIBASO_ENTERPRISE_CORE_ENABLED", True),
            timeout_seconds=get_float("DIBASO_ENTERPRISE_CORE_TIMEOUT_SECONDS", 10.0),
            circuit_failure_threshold=get_int("DIBASO_ENTERPRISE_CORE_CIRCUIT_THRESHOLD", 3),
            circuit_open_seconds=get_float("DIBASO_ENTERPRISE_CORE_CIRCUIT_OPEN_SECONDS", 30.0),
        )


class EnterpriseCoreClient:
    def __init__(self, config: EnterpriseCoreConfig) -> None:
        self._config = config
        self._http = httpx.AsyncClient(
            base_url=config.base_url, timeout=httpx.Timeout(config.timeout_seconds)
        )
        self._circuit = CircuitBreakerRegistry(service_name="enterprise-core")

    def _record_failure(self, operation: str) -> None:
        self._circuit.record_failure(
            _PROVIDER,
            _MODEL,
            operation,
            threshold=self._config.circuit_failure_threshold,
            open_seconds=self._config.circuit_open_seconds,
        )

    async def _request[T: BaseModel](
        self,
        method: str,
        path: str,
        operation: str,
        response_model: type[T],
        body: BaseModel | None = None,
    ) -> T:
        if not self._circuit.allow(_PROVIDER, _MODEL, operation):
            raise ServiceUnavailableError("Circuit breaker is open for Enterprise Core")
        headers = {}
        if request_id := current_request_id():
            headers["x-request-id"] = request_id
        if (trace_id := current_trace_id()) and (span_id := current_span_id()):
            headers["traceparent"] = build_traceparent(trace_id, span_id)
        attributes = {
            "enterprise_core.method": method,
            "enterprise_core.path": path,
            "enterprise_core.operation": operation,
        }
        try:
            with start_named_span(f"enterprise_core.{operation}", attributes=attributes):
                response = await self._http.request(
                    method, path, headers=headers, json=body.model_dump() if body else None
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 403:
                raise CapabilityDeniedError(operation) from exc
            if status == 404:
                raise EnterpriseCoreBoundaryError(
                    "NOT_FOUND", f"Enterprise Core found nothing on {operation}"
                ) from exc
            if status >= 500:
                self._record_failure(operation)
            raise ServiceUnavailableError(
                f"Enterprise Core returned {status} on {operation}"
            ) from exc
        except (httpx.TimeoutException, httpx.ConnectError) as exc:
            self._record_failure(operation)
            error_type = (
                EnterpriseCoreTimeoutError
                if isinstance(exc, httpx.TimeoutException)
                else EnterpriseCoreConnectionError
            )
            error = error_type(f"{type(exc).__name__} on {operation}: {exc}")
            log.warning(
                "enterprise_core_unreachable",
                extra={
                    "event": "enterprise_core_unreachable",
                    "payload": {"operation": operation, "path": path, "error_code": error.code},
                },
            )
            raise error from exc
        self._circuit.record_success(_PROVIDER, _MODEL, operation)
        return response_model.model_validate(response.json())

    @log_call("health")
    async def health(self) -> HealthResponse:
        return await self._request("GET", "/health", "health", HealthResponse)

    @log_call("capabilities")
    async def capabilities(self) -> CapabilitySet:
        return await self._request("GET", "/v1/capabilities", "capabilities", CapabilitySet)

    @log_call("search")
    async def search(self, request: SearchRequest) -> SearchResponse:
        return await self._request("POST", "/v1/search", "search", SearchResponse, request)

    @log_call("ingest")
    async def ingest(self, request: DocumentIngestRequest) -> DocumentIngestResponse:
        return await self._request(
            "POST", "/v1/documents/ingest", "ingest", DocumentIngestResponse, request
        )

    @log_call("evidence")
    async def evidence(self, document_id: str) -> EvidenceResponse:
        return await self._request(
            "GET", f"/v1/evidence/{document_id}", "evidence", EvidenceResponse
        )

    @log_call("probe")
    async def probe(self) -> CapabilityProbeResponse:
        """Health plus capabilities; never raises, reports `healthy=False` instead."""
        start = time.monotonic()
        try:
            health = await self.health()
            result = CapabilityProbeResponse(
                service_id="enterprise_core",
                healthy=health.status == "ok",
                version=health.version,
                capabilities=(await self.capabilities()).capabilities,
            )
            status = "ok"
        except Exception:
            record_ec_degradation(service="enterprise-core", reason="service_unavailable")
            result = CapabilityProbeResponse(service_id="enterprise_core", healthy=False)
            status = "error"
        latency = time.monotonic() - start
        record_ec_probe(service="enterprise-core", status=status, latency_seconds=latency)
        result.latency_ms = round(latency * 1000, 1)
        return result

    @log_call("close")
    async def close(self) -> None:
        await self._http.aclose()
