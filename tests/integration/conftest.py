"""Integration fixtures that need the service apps: ``ui_app`` mounts the UI runtime, ``migrated_pool`` is a pool on a database at Alembic head."""

from pathlib import Path

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from core_api.main import mount_ui_runtime
from dibaso_common.errors import register_exception_handlers
from fastapi import FastAPI


@pytest.fixture
def ui_app(pg_pool) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)
    mount_ui_runtime(app, pg_pool)
    return app


@pytest.fixture
def alembic_cfg(pg_env, monkeypatch) -> Config:
    alembic_dir = Path(__file__).resolve().parents[2] / "apps" / "core_api"
    cfg = Config(str(alembic_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(alembic_dir / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    return cfg


@pytest.fixture
async def migrated_pool(pg_env, alembic_cfg):
    command.upgrade(alembic_cfg, "head")
    async with asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4) as pool:
        yield pool
