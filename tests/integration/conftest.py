"""Integration fixtures that need the service apps; ``ui_app`` mounts the UI runtime per test pool."""

from __future__ import annotations

import pytest
from core_api.main import mount_ui_runtime
from dibaso_common.errors import register_exception_handlers
from fastapi import FastAPI


@pytest.fixture
def ui_app(pg_pool) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)
    mount_ui_runtime(app, pg_pool)
    return app
