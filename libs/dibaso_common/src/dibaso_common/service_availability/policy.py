"""Feature-gate helpers for service-dependent routes."""

from __future__ import annotations

from dibaso_common.observability import log_call

import functools
from collections.abc import Callable
from typing import Any

from fastapi import HTTPException

from ..errors import AppError
from .registry import ServiceRegistry


def require_service(service_id: str) -> Callable:
    """Decorator that gates a route on service availability.

    Usage::

        @app.get("/v1/search")
        @require_service("enterprise_core")
        @log_call("search")
        async def search(...):
            ...
    """

    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        @log_call("wrapper")
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            registry = ServiceRegistry.instance()
            if not registry.is_available(service_id):
                snapshot = registry.get_snapshot(service_id)
                raise AppError(
                    "SERVICE_UNAVAILABLE",
                    meta={
                        "service_id": service_id,
                        "degradation_reasons": [r.value for r in snapshot.degradation_reasons],
                    },
                )
            return await fn(*args, **kwargs)

        return wrapper

    return decorator


def is_feature_available(service_id: str, capability_name: str | None = None) -> bool:
    """Check if a feature depending on an external service is available."""
    registry = ServiceRegistry.instance()
    if not registry.is_available(service_id):
        return False
    if capability_name is not None:
        snapshot = registry.get_snapshot(service_id)
        return capability_name in snapshot.capabilities
    return True


def build_degradation_response(service_id: str) -> dict:
    """Build a structured 503 response for a degraded service."""
    registry = ServiceRegistry.instance()
    snapshot = registry.get_snapshot(service_id)
    return {
        "service_id": service_id,
        "available": snapshot.available,
        "degradation_reasons": [r.value for r in snapshot.degradation_reasons],
        "checked_at": snapshot.checked_at.isoformat() if snapshot.checked_at else None,
    }
