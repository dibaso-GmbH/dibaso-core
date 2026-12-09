"""Integration fixtures: ``ui_app`` mounts the UI runtime, ``migrated_pool`` is a pool on a database at Alembic head, ``validator_url`` serves the KoSIT validator container."""

from pathlib import Path

import asyncpg
import pytest
from alembic import command
from alembic.config import Config
from core_api.main import mount_ui_runtime
from dibaso_common.errors import register_exception_handlers
from fastapi import FastAPI
from testcontainers.core.container import DockerContainer
from testcontainers.core.image import DockerImage
from testcontainers.core.wait_strategies import HttpWaitStrategy

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def ui_app(pg_pool) -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)
    mount_ui_runtime(app, pg_pool)
    return app


@pytest.fixture
def alembic_cfg(pg_env, monkeypatch) -> Config:
    alembic_dir = ROOT / "apps" / "core_api"
    cfg = Config(str(alembic_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(alembic_dir / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    return cfg


@pytest.fixture
async def migrated_pool(pg_env, alembic_cfg):
    command.upgrade(alembic_cfg, "head")
    async with asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4) as pool:
        yield pool


@pytest.fixture(scope="session")
def validator_url():
    with (
        DockerImage(path=ROOT / "infra" / "kosit", tag="dibaso/kosit-validator:local") as image,
        DockerContainer(str(image))
        .with_exposed_ports(8080)
        .waiting_for(HttpWaitStrategy(8080, "/server/health")) as container,
    ):
        yield f"http://{container.get_container_host_ip()}:{container.get_exposed_port(8080)}"
