from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from .config import load_observability_config
from .context import new_span_id, new_trace_id

try:
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import (
        DEPLOYMENT_ENVIRONMENT,
        SERVICE_NAME,
        SERVICE_VERSION,
        Resource,
    )
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.trace.sampling import ParentBased, TraceIdRatioBased
except Exception:  # pragma: no cover
    trace = None
    OTLPSpanExporter = None
    SERVICE_NAME = None
    SERVICE_VERSION = None
    DEPLOYMENT_ENVIRONMENT = None
    Resource = None
    TracerProvider = None
    BatchSpanProcessor = None
    TraceIdRatioBased = None
    ParentBased = None


@dataclass(frozen=True, slots=True)
class TraceContext:
    request_id: str
    trace_id: str
    span_id: str


def init_tracing(service_name: str) -> None:
    cfg = load_observability_config(service_name)
    if not cfg.otlp_endpoint or trace is None or OTLPSpanExporter is None:
        return
    resource = Resource.create(
        {
            SERVICE_NAME: service_name,
            SERVICE_VERSION: cfg.service_version,
            DEPLOYMENT_ENVIRONMENT: cfg.service_env,
        }
    )
    sampler = (
        ParentBased(TraceIdRatioBased(cfg.otel_sample_ratio))
        if ParentBased and TraceIdRatioBased
        else None
    )
    provider = TracerProvider(resource=resource, sampler=sampler)
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=cfg.otlp_endpoint)))
    trace.set_tracer_provider(provider)


def extract_or_create_trace_context(request_id: str, traceparent: str | None) -> TraceContext:
    if traceparent:
        parts = traceparent.strip().split("-")
        if len(parts) == 4 and len(parts[1]) == 32 and len(parts[2]) == 16:
            return TraceContext(request_id=request_id, trace_id=parts[1], span_id=parts[2])
    return TraceContext(request_id=request_id, trace_id=new_trace_id(), span_id=new_span_id())


def build_traceparent(trace_id: str, span_id: str) -> str:
    return f"00-{trace_id}-{span_id}-01"


def get_current_trace_id() -> str | None:
    try:
        if trace is None:
            return None
        span = trace.get_current_span()
        ctx = span.get_span_context()
        if not ctx or not getattr(ctx, "is_valid", False):
            return None
        return format(ctx.trace_id, "032x")
    except Exception:
        return None


def get_current_span_id() -> str | None:
    try:
        if trace is None:
            return None
        span = trace.get_current_span()
        ctx = span.get_span_context()
        if not ctx or not getattr(ctx, "is_valid", False):
            return None
        return format(ctx.span_id, "016x")
    except Exception:
        return None


def add_safe_span_attributes(attrs: dict[str, Any]) -> None:
    if trace is None:
        return
    from .redaction import redact_value

    span = trace.get_current_span()
    for key, value in attrs.items():
        if value is None:
            continue
        try:
            safe_value = redact_value(key, value)
            span.set_attribute(
                key,
                safe_value if isinstance(safe_value, (str, int, float, bool)) else str(safe_value),
            )
        except Exception:
            continue


def set_span_error(exc: Exception) -> None:
    if trace is None:
        return
    span = trace.get_current_span()
    try:
        span.record_exception(exc)
        span.set_attribute("error", True)
        span.set_attribute("error.type", exc.__class__.__name__)
        span.set_attribute("error.message", str(exc))
    except Exception:
        pass


@contextmanager
def start_named_span(name: str, *, attributes: dict[str, Any] | None = None):
    if trace is None:
        yield None
        return
    tracer = trace.get_tracer("dibaso")
    with tracer.start_as_current_span(name) as span:
        if attributes:
            add_safe_span_attributes(attributes)
        yield span
