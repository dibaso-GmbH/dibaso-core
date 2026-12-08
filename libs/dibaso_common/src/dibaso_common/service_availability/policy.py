"""Feature gates for routes that depend on an external service."""

import functools
from collections.abc import Callable
from typing import Any

from ..errors import AppError
from ..observability import log_call
from .registry import ServiceRegistry


def require_service(service_id: str) -> Callable:
    """Route decorator: raise ``SERVICE_UNAVAILABLE`` unless the cached snapshot says the service is up."""

    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        @log_call("wrapper")
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            snapshot = ServiceRegistry.instance().get_snapshot(service_id)
            if not snapshot.available:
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
    snapshot = ServiceRegistry.instance().get_snapshot(service_id)
    return snapshot.available and (
        capability_name is None or capability_name in snapshot.capabilities
    )


def build_degradation_response(service_id: str) -> dict:
    snapshot = ServiceRegistry.instance().get_snapshot(service_id)
    return {
        "service_id": service_id,
        "available": snapshot.available,
        "degradation_reasons": [r.value for r in snapshot.degradation_reasons],
        "checked_at": snapshot.checked_at.isoformat() if snapshot.checked_at else None,
    }
