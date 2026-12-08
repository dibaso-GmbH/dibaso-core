"""Logging, metrics, tracing, redaction and request correlation shared by every service."""

from .audit import make_audit_payload, write_audit_event
from .config import ObservabilityConfig, load_observability_config
from .context import (
    RequestContext,
    bind_request_context,
    clear_request_context,
    current_request_context,
    current_request_id,
    current_span_id,
    current_trace_id,
    new_request_id,
    new_span_id,
    new_trace_id,
    update_request_context,
)
from .logging import configure_logging
from .metrics import (
    metrics_response,
    record_ai_concurrency_rejection,
    record_ai_fallback,
    record_ai_first_token,
    record_ai_request,
    record_ai_retry,
    record_ec_degradation,
    record_ec_probe,
    record_hitl_decision,
    record_hitl_request,
    record_http_request,
    record_i18n_missing_key,
    record_notification_delivery,
    record_worker_heartbeat,
    set_ai_circuit_open,
)
from .middleware import RequestContextMiddleware
from .operators import log_call, logged_block
from .redaction import redact_mapping, redact_value
from .tracing import (
    add_safe_span_attributes,
    build_traceparent,
    extract_or_create_trace_context,
    init_tracing,
    start_named_span,
)

__all__ = [
    "ObservabilityConfig",
    "RequestContext",
    "RequestContextMiddleware",
    "bind_request_context",
    "build_traceparent",
    "clear_request_context",
    "configure_logging",
    "current_request_context",
    "current_request_id",
    "current_span_id",
    "current_trace_id",
    "extract_or_create_trace_context",
    "init_tracing",
    "load_observability_config",
    "make_audit_payload",
    "write_audit_event",
    "metrics_response",
    "new_request_id",
    "new_span_id",
    "new_trace_id",
    "record_ai_request",
    "record_ai_retry",
    "record_ai_fallback",
    "record_ai_first_token",
    "record_ai_concurrency_rejection",
    "record_http_request",
    "record_notification_delivery",
    "record_worker_heartbeat",
    "record_hitl_request",
    "record_hitl_decision",
    "record_ec_probe",
    "record_ec_degradation",
    "record_i18n_missing_key",
    "set_ai_circuit_open",
    "add_safe_span_attributes",
    "start_named_span",
    "redact_mapping",
    "redact_value",
    "update_request_context",
    "log_call",
    "logged_block",
]
