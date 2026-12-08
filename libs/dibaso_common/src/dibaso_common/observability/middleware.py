"""Middleware that binds request/trace ids, echoes them in response headers and records HTTP metrics."""

import logging
import re
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from .config import load_observability_config
from .context import bind_request_context, clear_request_context, new_request_id
from .metrics import record_http_request
from .tracing import build_traceparent, extract_or_create_trace_context

_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{8,128}$")


class RequestContextMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, service_name: str) -> None:
        super().__init__(app)
        self._service_name = service_name
        self._cfg = load_observability_config(service_name)
        self._log = logging.getLogger(service_name)

    def _safe_request_id(self, value: str | None) -> str:
        if value and _REQUEST_ID_RE.match(value):
            return value
        return new_request_id()

    async def dispatch(self, request: Request, call_next):
        started = time.perf_counter()
        incoming_request_id = self._safe_request_id(
            request.headers.get(self._cfg.request_id_header)
        )
        trace = extract_or_create_trace_context(
            incoming_request_id, request.headers.get("traceparent")
        )
        route_obj = request.scope.get("route")
        path_template = getattr(route_obj, "path", request.url.path)
        bind_request_context(
            request_id=trace.request_id,
            trace_id=trace.trace_id,
            span_id=trace.span_id,
            service_name=self._service_name,
            route=path_template,
            method=request.method,
        )
        request.state.request_id = trace.request_id
        request.state.trace_id = trace.trace_id
        request.state.traceparent = build_traceparent(trace.trace_id, trace.span_id)
        status = 500
        try:
            response = await call_next(request)
            status = getattr(response, "status_code", 200)
            response.headers[self._cfg.request_id_header] = trace.request_id
            if self._cfg.trace_response_header:
                response.headers["traceparent"] = request.state.traceparent
            return response
        finally:
            duration = time.perf_counter() - started
            record_http_request(
                service=self._service_name,
                method=request.method,
                path=path_template,
                status_code=status,
                duration_seconds=duration,
            )
            self._log.info(
                "request_complete",
                extra={
                    "event": "request_complete",
                    "status_code": status,
                    "duration_ms": round(duration * 1000.0, 3),
                    "payload": {"path": path_template, "method": request.method},
                },
            )
            clear_request_context()
