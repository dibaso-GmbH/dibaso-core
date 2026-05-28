"""Route-collision guard for the generic UI runtime (plan 120 P1).

After ``bootstrap_ui_runtime`` is included on the FastAPI app — and any
legacy routers are included too — call
``assert_no_route_collisions(app)`` to refuse startup if any two routes
under ``/v1/ui/*`` share the same (method, path) tuple. FastAPI's
first-match dispatch silently shadows duplicates, which is exactly the
class of bug that hid the legacy-customer-router shadow for months
(see LESSONS_LEARNED.md 2026-05-28 entries).

Developer escape hatch: ``DIBASO_ALLOW_ROUTE_COLLISIONS=1`` downgrades
to a WARN log line. Default is hard-fail in all environments.
"""

from __future__ import annotations

import logging
import os
from collections import defaultdict
from typing import Iterable

from dibaso_common.errors import AppError

log = logging.getLogger("dibaso.ui_runtime.collision")

__all__ = ["assert_no_route_collisions"]


def _iter_route_keys(app, *, prefix: str) -> Iterable[tuple[str, str]]:
    for route in getattr(app, "routes", []):
        path = getattr(route, "path", None)
        methods = getattr(route, "methods", None) or set()
        if not path or not path.startswith(prefix):
            continue
        for method in methods:
            yield (method.upper(), path)


def assert_no_route_collisions(app, *, prefix: str = "/v1/ui") -> None:
    """Raise ``AppError('UI_ROUTE_COLLISION')`` on any duplicate (method, path).

    Parameters
    ----------
    app : FastAPI
        The bound application. Must have its ``routes`` populated.
    prefix : str, default ``/v1/ui``
        Only routes under this prefix are checked; everything else is
        out of scope for the guard.

    Behavior
    --------
    * Walks ``app.routes`` and groups by ``(method, path)``.
    * Any key with count > 1 is a duplicate. Raises with a list of
      offending paths in ``meta.duplicates``.
    * If ``DIBASO_ALLOW_ROUTE_COLLISIONS`` is truthy, logs WARN and
      returns instead of raising — strictly a developer override.
    """
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for key in _iter_route_keys(app, prefix=prefix):
        counts[key] += 1

    duplicates = sorted(
        f"{method} {path}" for (method, path), n in counts.items() if n > 1
    )
    if not duplicates:
        return

    if os.environ.get("DIBASO_ALLOW_ROUTE_COLLISIONS"):
        log.warning(
            "UI_ROUTE_COLLISION suppressed by DIBASO_ALLOW_ROUTE_COLLISIONS: %s",
            duplicates,
        )
        return

    raise AppError(
        "UI_ROUTE_COLLISION",
        meta={
            "path": duplicates[0],
            "duplicates": duplicates,
            "prefix": prefix,
        },
    )
