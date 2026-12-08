"""Per-request correlation context (request, trace and span ids) held in a context variable."""

import contextvars
import secrets
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class RequestContext:
    request_id: str
    trace_id: str
    span_id: str
    service_name: str | None = None
    route: str | None = None
    method: str | None = None
    principal_type: str | None = None
    ai_provider_alias: str | None = None
    ai_model_alias: str | None = None
    ai_operation: str | None = None
    extras: dict[str, Any] = field(default_factory=dict)


_request_context_var: contextvars.ContextVar[RequestContext | None] = contextvars.ContextVar(
    "dibaso_request_context", default=None
)


def new_request_id() -> str:
    return secrets.token_hex(16)


def new_trace_id() -> str:
    return secrets.token_hex(16)


def new_span_id() -> str:
    return secrets.token_hex(8)


def bind_request_context(
    *,
    request_id: str,
    trace_id: str,
    span_id: str,
    service_name: str | None = None,
    route: str | None = None,
    method: str | None = None,
) -> RequestContext:
    ctx = RequestContext(
        request_id=request_id,
        trace_id=trace_id,
        span_id=span_id,
        service_name=service_name,
        route=route,
        method=method,
    )
    _request_context_var.set(ctx)
    return ctx


def update_request_context(**changes: Any) -> RequestContext | None:
    """Set known fields; unknown keys go to ``extras``. No-op outside a request."""
    ctx = _request_context_var.get()
    if ctx is None:
        return None
    for key, value in changes.items():
        if hasattr(ctx, key):
            setattr(ctx, key, value)
        else:
            ctx.extras[key] = value
    return ctx


def clear_request_context() -> None:
    _request_context_var.set(None)


def current_request_context() -> RequestContext | None:
    return _request_context_var.get()


def current_request_id() -> str | None:
    ctx = current_request_context()
    return ctx.request_id if ctx else None


def current_trace_id() -> str | None:
    ctx = current_request_context()
    return ctx.trace_id if ctx else None


def current_span_id() -> str | None:
    ctx = current_request_context()
    return ctx.span_id if ctx else None
