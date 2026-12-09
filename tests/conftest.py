"""Shared fixtures: one Postgres container per session, a fresh initdb database per test, seeds and dev auth."""

import uuid
from pathlib import Path

import asyncpg
import httpx
import pytest
from alembic import command
from alembic.config import Config
from dibaso_ai_runtime import AIRuntimeService
from dibaso_ai_runtime.testing import provider_from_asgi_app
from dibaso_testkit import PostgresTestEnvFactory, create_vllm_openai_mock_app

ROOT = Path(__file__).resolve().parents[1]

_SEED_PLACE_ALIASES_SQL = """
INSERT INTO mdm.semantic_place (place_id, canonical_name, country_code, feature_class, feature_code)
VALUES
    (2660646, 'GENEVE',  'CH', 'P', 'PPLA'),
    (2657896, 'ZURICH',  'CH', 'P', 'PPLA'),
    (2661552, 'BERN',    'CH', 'P', 'PPLC'),
    (2867714, 'MUNCHEN', 'DE', 'P', 'PPLA'),
    (2886242, 'KOLN',    'DE', 'P', 'PPLA3'),
    (2950159, 'BERLIN',  'DE', 'P', 'PPLC'),
    (2761369, 'WIEN',    'AT', 'P', 'PPLC'),
    (3099434, 'GDANSK',  'PL', 'P', 'PPLA'),
    (667268,  'SIBIU',   'RO', 'P', 'PPLA')
ON CONFLICT (place_id) DO NOTHING;

INSERT INTO mdm.semantic_place_alias (place_id, alias, language_code, is_preferred)
VALUES
    (2660646, 'Genève',      'fr', true),
    (2660646, 'Geneve',      'fr', false),
    (2660646, 'Genf',        'de', false),
    (2660646, 'Geneva',      'en', false),
    (2657896, 'Zürich',      'de', true),
    (2657896, 'Zurich',      'de', false),
    (2657896, 'Zuerich',     'de', false),
    (2867714, 'München',     'de', true),
    (2867714, 'Munchen',     'de', false),
    (2867714, 'Munich',      'en', false),
    (2886242, 'Köln',        'de', true),
    (2886242, 'Koln',        'de', false),
    (2886242, 'Cologne',     'en', false),
    (3099434, 'Gdańsk',      'pl', true),
    (3099434, 'Gdansk',      'pl', false),
    (3099434, 'Danzig',      'de', false),
    (667268,  'Sibiu',       'ro', true),
    (667268,  'Hermannstadt','de', false)
ON CONFLICT DO NOTHING;
"""


@pytest.fixture(scope="session")
async def pg_factory():
    factory = PostgresTestEnvFactory(ROOT / "infra" / "postgres" / "initdb")
    try:
        await factory.astart()
    except Exception as exc:
        pytest.skip(f"Docker/Postgres test container unavailable: {exc!r}")
    yield factory
    factory.stop()


@pytest.fixture
async def pg_env(pg_factory):
    async with pg_factory.isolated_db() as env:
        yield env


@pytest.fixture
async def pg_pool(pg_env):
    async with asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=5) as pool:
        yield pool


@pytest.fixture
async def migrated_pool(pg_env, monkeypatch):
    """``pg_env`` upgraded to alembic head, as a pool of the superuser."""
    cfg = Config(str(ROOT / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    command.upgrade(cfg, "head")
    async with asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4) as pool:
        yield pool


@pytest.fixture
async def seed_place_aliases(pg_env):
    """Minimal DACH place aliases for city exonym resolution (Genf -> GENEVE)."""
    from dibaso_examples.master_data import _reset_place_alias_cache

    _reset_place_alias_cache()
    conn = await pg_env.connect()
    try:
        await conn.execute(_SEED_PLACE_ALIASES_SQL)
    finally:
        await conn.close()
    yield
    _reset_place_alias_cache()


@pytest.fixture
async def seed_reference_addresses(pg_env, tmp_path):
    """Load every provider's sample reference addresses through the real importer."""
    from dibaso_address import importer, sources
    from dibaso_address.providers import PROVIDERS

    conn = await pg_env.connect()
    try:
        for country in PROVIDERS:
            await importer.load(conn, country, await sources.fetch(country, "sample", tmp_path))
    finally:
        await conn.close()


@pytest.fixture
def mock_ai_service():
    """``mock_ai_service(mode)``: an AIRuntimeService answered by the in-process vLLM mock."""

    def make(mode: str = "ok") -> AIRuntimeService:
        app = create_vllm_openai_mock_app(mode=mode)
        return AIRuntimeService(
            service_name="test",
            provider_factory=lambda _request: provider_from_asgi_app(
                app=app, api_key="test-key", model_name="mock-model"
            ),
        )

    return make


@pytest.fixture
async def ai_demo(monkeypatch):
    """httpx client for agent_api with dev auth and the offline AI demo mock."""
    for key in ("DIBASO_AI_DEMO_MOCK", "DIBASO_ENABLE_DEMO_ENDPOINTS"):
        monkeypatch.setenv(key, "1")
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    from agent_api.main import app

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


@pytest.fixture
def dev_auth_headers(monkeypatch):
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    def make(
        tenant_id: uuid.UUID,
        principal_id: uuid.UUID | None = None,
        principal_type: str = "HUMAN",
        roles: str = "tenant_user,extension_admin",
    ) -> dict[str, str]:
        return {
            "x-dibaso-tenant-id": str(tenant_id),
            "x-dibaso-principal-id": str(principal_id or uuid.uuid4()),
            "x-dibaso-principal-type": principal_type,
            "x-dibaso-roles": roles,
        }

    return make


@pytest.fixture
async def tenant_seed(pg_env):
    async def seed(tenant_id: uuid.UUID, name: str = "Tenant A") -> None:
        conn = await pg_env.connect()
        try:
            await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
            await conn.execute(
                "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
                tenant_id,
                uuid.uuid4(),
                name,
            )
        finally:
            await conn.close()

    return seed
