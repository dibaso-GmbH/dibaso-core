from __future__ import annotations

import contextvars
import hashlib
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
    tenant_hash: str | None = None
    principal_hash: str | None = None
    tenant_group_hash: str | None = None
    workflow_id: str | None = None
    job_id: str | None = None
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


def _hash_value(value: Any | None) -> str | None:
    if value is None:
        return None
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()[:16]


def bind_request_context(
    *,
    request_id: str,
    trace_id: str,
    span_id: str,
    service_name: str | None = None,
    route: str | None = None,
    method: str | None = None,
    principal_type: str | None = None,
    tenant_id: Any | None = None,
    principal_id: Any | None = None,
    tenant_group_id: Any | None = None,
    workflow_id: str | None = None,
    job_id: str | None = None,
    ai_provider_alias: str | None = None,
    ai_model_alias: str | None = None,
    ai_operation: str | None = None,
    extras: dict[str, Any] | None = None,
) -> RequestContext:
    ctx = RequestContext(
        request_id=request_id,
        trace_id=trace_id,
        span_id=span_id,
        service_name=service_name,
        route=route,
        method=method,
        principal_type=principal_type,
        tenant_hash=_hash_value(tenant_id),
        principal_hash=_hash_value(principal_id),
        tenant_group_hash=_hash_value(tenant_group_id),
        workflow_id=workflow_id,
        job_id=job_id,
        ai_provider_alias=ai_provider_alias,
        ai_model_alias=ai_model_alias,
        ai_operation=ai_operation,
        extras=dict(extras or {}),
    )
    _request_context_var.set(ctx)
    return ctx


def update_request_context(**changes: Any) -> RequestContext | None:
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


def current_service_name() -> str | None:
    ctx = current_request_context()
    return ctx.service_name if ctx else None
