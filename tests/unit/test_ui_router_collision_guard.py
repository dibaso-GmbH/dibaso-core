"""Plan 120 P1 — route collision guard tests.

Asserts the guard raises AppError on duplicate (method, path) under
/v1/ui/* and respects the developer-override env flag.
"""
from __future__ import annotations

import pytest
from fastapi import FastAPI

from dibaso_common.errors import AppError
from dibaso_ui_runtime.collision_guard import assert_no_route_collisions


def _app_with_two_routes(path: str, method: str = "GET") -> FastAPI:
    app = FastAPI()

    async def handler_a():  # pragma: no cover - body unused
        return {"src": "a"}

    async def handler_b():  # pragma: no cover - body unused
        return {"src": "b"}

    app.add_api_route(path, handler_a, methods=[method])
    app.add_api_route(path, handler_b, methods=[method])
    return app


def test_guard_passes_when_no_collisions() -> None:
    app = FastAPI()
    app.add_api_route("/v1/ui/data/{entity}/list", lambda: {}, methods=["POST"])
    app.add_api_route("/v1/ui/data/{entity}/{pk}", lambda: {}, methods=["GET"])
    # Should not raise.
    assert_no_route_collisions(app)


def test_guard_raises_on_duplicate_get() -> None:
    app = _app_with_two_routes("/v1/ui/data/customer/list", "GET")
    with pytest.raises(AppError) as exc:
        assert_no_route_collisions(app)
    assert exc.value.code == "UI_ROUTE_COLLISION"
    assert "/v1/ui/data/customer/list" in str(exc.value.meta.get("duplicates", []))


def test_guard_ignores_routes_outside_prefix() -> None:
    app = _app_with_two_routes("/external/customer/list", "GET")
    # Outside /v1/ui/* — not our concern.
    assert_no_route_collisions(app)


def test_guard_honours_dev_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_ALLOW_ROUTE_COLLISIONS", "1")
    app = _app_with_two_routes("/v1/ui/data/customer/list", "POST")
    # Suppressed to WARN — no raise.
    assert_no_route_collisions(app)
