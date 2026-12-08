"""Enterprise Core typed client with resilience primitives."""

from __future__ import annotations

import logging

import httpx
from dibaso_ai_runtime.circuit import CircuitBreakerRegistry
from dibaso_ai_runtime.models import CircuitPolicy, RetryPolicy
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
from dibaso_enterprise_core_contracts import (
    CapabilityDeniedError,
    CapabilityProbeResponse,
    CapabilitySet,
    DocumentIngestRequest,
    DocumentIngestResponse,
    EnterpriseCoreBoundaryError,
    EnterpriseCoreTimeoutError,
    EvidenceResponse,
    HealthResponse,
    SearchRequest,
    SearchResponse,
    ServiceUnavailableError,
)

from .config import EnterpriseCoreConfig
from .errors import EnterpriseCoreConnectionError

log = logging.getLogger("dibaso.enterprise_core.client")

_PROVIDER = "enterprise_core"
_MODEL = "default"


class EnterpriseCoreClient:
    """Async typed client for the Enterprise Core external service."""

    def __init__(self, config: EnterpriseCoreConfig | None = None) -> None:
        self._config = config or EnterpriseCoreConfig.from_env()
        self._http = httpx.AsyncClient(
            base_url=self._config.base_url,
            timeout=httpx.Timeout(self._config.timeout_seconds),
        )
        self._retry_policy = RetryPolicy(
            max_attempts=self._config.retry_max_attempts,
            base_delay_seconds=self._config.retry_base_delay,
            max_delay_seconds=self._config.retry_max_delay,
            jitter=True,
        )
        self._circuit = CircuitBreakerRegistry(service_name="enterprise-core")
        self._circuit_policy = CircuitPolicy(
            failure_threshold=self._config.circuit_failure_threshold,
            open_seconds=self._config.circuit_open_seconds,
        )

    @property
    def config(self) -> EnterpriseCoreConfig:
        return self._config

    @property
    def enabled(self) -> bool:
        return self._config.enabled

    def _headers(self) -> dict[str, str]:
        """Build request headers with correlation context."""
        headers: dict[str, str] = {}
        request_id = current_request_id()
        if request_id:
            headers["x-request-id"] = request_id
        trace_id = current_trace_id()
        span_id = current_span_id()
        if trace_id and span_id:
            headers["traceparent"] = build_traceparent(trace_id, span_id)
        return headers

    async def _request(
        self,
        method: str,
        path: str,
        *,
        operation: str,
        json_body: dict | None = None,
    ) -> httpx.Response:
        """Execute an HTTP request with circuit breaker protection."""
        if not self._circuit.allow(_PROVIDER, _MODEL, operation):
            raise ServiceUnavailableError("Circuit breaker is open for Enterprise Core")

        try:
            with start_named_span(
                f"enterprise_core.{operation}",
                attributes={
                    "enterprise_core.method": method,
                    "enterprise_core.path": path,
                    "enterprise_core.operation": operation,
                },
            ):
                response = await self._http.request(
                    method,
                    path,
                    headers=self._headers(),
                    json=json_body,
                )
                response.raise_for_status()
                self._circuit.record_success(_PROVIDER, _MODEL, operation)
                return response

        except httpx.TimeoutException as exc:
            self._circuit.record_failure(
                _PROVIDER,
                _MODEL,
                operation,
                threshold=self._circuit_policy.failure_threshold,
                open_seconds=self._circuit_policy.open_seconds,
            )
            log.warning(
                "enterprise_core_timeout",
                extra={
                    "event": "enterprise_core_timeout",
                    "payload": {"operation": operation, "path": path},
                },
            )
            raise EnterpriseCoreTimeoutError(f"Timeout on {operation}: {exc}") from exc

        except httpx.ConnectError as exc:
            self._circuit.record_failure(
                _PROVIDER,
                _MODEL,
                operation,
                threshold=self._circuit_policy.failure_threshold,
                open_seconds=self._circuit_policy.open_seconds,
            )
            log.warning(
                "enterprise_core_connection_error",
                extra={
                    "event": "enterprise_core_connection_error",
                    "payload": {"operation": operation},
                },
            )
            raise EnterpriseCoreConnectionError(f"Connection failed on {operation}: {exc}") from exc

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 403:
                raise CapabilityDeniedError(operation) from exc
            if exc.response.status_code == 404:
                raise EnterpriseCoreBoundaryError(
                    "NOT_FOUND", f"Enterprise Core found nothing on {operation}"
                ) from exc
            if exc.response.status_code >= 500:
                self._circuit.record_failure(
                    _PROVIDER,
                    _MODEL,
                    operation,
                    threshold=self._circuit_policy.failure_threshold,
                    open_seconds=self._circuit_policy.open_seconds,
                )
            raise ServiceUnavailableError(
                f"Enterprise Core returned {exc.response.status_code} on {operation}"
            ) from exc

    @log_call("health")
    async def health(self) -> HealthResponse:
        """Probe service health."""
        resp = await self._request("GET", "/health", operation="health")
        return HealthResponse.model_validate(resp.json())

    @log_call("capabilities")
    async def capabilities(self) -> CapabilitySet:
        """Query available capabilities."""
        resp = await self._request("GET", "/v1/capabilities", operation="capabilities")
        return CapabilitySet.model_validate(resp.json())

    @log_call("search")
    async def search(self, request: SearchRequest) -> SearchResponse:
        """Execute a search query."""
        resp = await self._request(
            "POST",
            "/v1/search",
            operation="search",
            json_body=request.model_dump(),
        )
        return SearchResponse.model_validate(resp.json())

    @log_call("ingest")
    async def ingest(self, request: DocumentIngestRequest) -> DocumentIngestResponse:
        """Ingest a document."""
        resp = await self._request(
            "POST",
            "/v1/documents/ingest",
            operation="ingest",
            json_body=request.model_dump(),
        )
        return DocumentIngestResponse.model_validate(resp.json())

    @log_call("evidence")
    async def evidence(self, document_id: str) -> EvidenceResponse:
        """Retrieve evidence for a document."""
        resp = await self._request(
            "GET",
            f"/v1/evidence/{document_id}",
            operation="evidence",
        )
        return EvidenceResponse.model_validate(resp.json())

    @log_call("probe")
    async def probe(self) -> CapabilityProbeResponse:
        """Full capability probe with health + capabilities + latency."""
        import time

        start = time.monotonic()
        try:
            health = await self.health()
            caps = await self.capabilities()
            latency_ms = (time.monotonic() - start) * 1000
            record_ec_probe(
                service="enterprise-core", status="ok", latency_seconds=latency_ms / 1000
            )
            return CapabilityProbeResponse(
                service_id="enterprise_core",
                healthy=health.status == "ok",
                version=health.version,
                capabilities=caps.capabilities,
                latency_ms=round(latency_ms, 1),
            )
        except Exception:
            latency_ms = (time.monotonic() - start) * 1000
            record_ec_probe(
                service="enterprise-core", status="error", latency_seconds=latency_ms / 1000
            )
            record_ec_degradation(service="enterprise-core", reason="service_unavailable")
            return CapabilityProbeResponse(
                service_id="enterprise_core",
                healthy=False,
                capabilities=[],
                latency_ms=round(latency_ms, 1),
            )

    @log_call("close")
    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._http.aclose()
