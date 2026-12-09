"""Refuses startup when two ``/v1/ui`` routes share a (method, path), since FastAPI silently serves the first; ``DIBASO_ALLOW_ROUTE_COLLISIONS=1`` downgrades to a warning."""

import logging
import os
from collections import Counter

from dibaso_common.errors import AppError
from fastapi import FastAPI

log = logging.getLogger("dibaso.ui_runtime.collision")


def assert_no_route_collisions(app: FastAPI) -> None:
    counts = Counter(
        f"{method.upper()} {route.path}"
        for route in app.routes
        if getattr(route, "path", "").startswith("/v1/ui")
        for method in getattr(route, "methods", None) or ()
    )
    duplicates = sorted(key for key, n in counts.items() if n > 1)
    if not duplicates:
        return
    if os.environ.get("DIBASO_ALLOW_ROUTE_COLLISIONS"):
        log.warning(
            "UI_ROUTE_COLLISION suppressed by DIBASO_ALLOW_ROUTE_COLLISIONS: %s", duplicates
        )
        return
    raise AppError(
        "UI_ROUTE_COLLISION",
        meta={"path": duplicates[0], "duplicates": duplicates, "prefix": "/v1/ui"},
    )
