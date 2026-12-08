from __future__ import annotations

import uuid
from pathlib import Path

import pytest

try:  # pragma: no cover - depends on optional integration-test dependencies
    import asyncpg  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    asyncpg = None  # type: ignore[assignment]

try:  # pragma: no cover - depends on optional integration-test dependencies
    from dibaso_testkit import PostgresTestEnvFactory  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    PostgresTestEnvFactory = None  # type: ignore[assignment]


@pytest.fixture(scope="session")
async def pg_factory() -> PostgresTestEnvFactory:
    """Session-scoped Postgres container (Docker required)."""
    if PostgresTestEnvFactory is None:
        pytest.skip("dibaso_testkit is not installed; skipping Docker-backed integration tests")

    repo_root = Path(__file__).resolve().parents[1]
    initdb_dir = repo_root / "infra" / "postgres" / "initdb"

    factory = PostgresTestEnvFactory(initdb_dir=initdb_dir, include_seed_sql=False)

    try:
        await factory.astart()
    except Exception as exc:  # pragma: no cover
        pytest.skip(f"Docker/Postgres test container unavailable: {exc!r}")

    yield factory

    factory.stop()


@pytest.fixture
async def pg_env(pg_factory: PostgresTestEnvFactory):
    """Function-scoped isolated database."""
    async with pg_factory.isolated_db() as env:
        yield env


# ---------------------------------------------------------------------------
# Minimal DACH place aliases for test city exonym resolution
# ---------------------------------------------------------------------------

_SEED_PLACE_ALIASES_SQL = """
-- Minimal DACH place aliases for integration tests.
-- Full GeoNames data is loaded via: python scripts/import_geonames_aliases.py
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
    -- Geneva
    (2660646, 'Genève',      'fr', true),
    (2660646, 'Geneve',      'fr', false),
    (2660646, 'Genf',        'de', false),
    (2660646, 'Geneva',      'en', false),
    -- Zurich
    (2657896, 'Zürich',      'de', true),
    (2657896, 'Zurich',      'de', false),
    (2657896, 'Zuerich',     'de', false),
    -- Munich
    (2867714, 'München',     'de', true),
    (2867714, 'Munchen',     'de', false),
    (2867714, 'Munich',      'en', false),
    -- Cologne
    (2886242, 'Köln',        'de', true),
    (2886242, 'Koln',        'de', false),
    (2886242, 'Cologne',     'en', false),
    -- Gdansk
    (3099434, 'Gdańsk',      'pl', true),
    (3099434, 'Gdansk',      'pl', false),
    (3099434, 'Danzig',      'de', false),
    -- Sibiu / Hermannstadt
    (667268,  'Sibiu',       'ro', true),
    (667268,  'Hermannstadt','de', false)
ON CONFLICT DO NOTHING;
"""


@pytest.fixture(scope="session")
def _seed_place_aliases_sql():
    """Return the seed SQL for place aliases."""
    return _SEED_PLACE_ALIASES_SQL


@pytest.fixture
async def seed_place_aliases(pg_env):
    """Seed minimal DACH place aliases into the test DB.

    Use this fixture in integration tests that rely on city exonym resolution
    (e.g. Genf → GENEVE).  Runs after Alembic migrations create the
    semantic_place / semantic_place_alias tables.
    """
    # Reset the module-level cache so that aliases are loaded fresh from THIS test DB.
    try:
        from dibaso_examples.master_data import _reset_place_alias_cache

        _reset_place_alias_cache()
    except ImportError:
        pass

    conn = await pg_env.connect()
    try:
        await conn.execute(_SEED_PLACE_ALIASES_SQL)
    finally:
        await conn.close()

    yield

    # Reset again on teardown to avoid leaking into subsequent tests.
    try:
        from dibaso_examples.master_data import _reset_place_alias_cache

        _reset_place_alias_cache()
    except ImportError:
        pass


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
def dev_auth_headers(monkeypatch):
    """Enable simple dev auth mode and provide a helper for request headers."""
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    def _make(
        tenant_id: uuid.UUID,
        principal_id: uuid.UUID | None = None,
        principal_type: str = "HUMAN",
        roles: str = "tenant_user,extension_admin",
    ):
        return {
            "x-dibaso-tenant-id": str(tenant_id),
            "x-dibaso-principal-id": str(principal_id or uuid.uuid4()),
            "x-dibaso-principal-type": principal_type,
            "x-dibaso-roles": roles,
        }

    return _make


@pytest.fixture
async def tenant_seed(pg_env):
    """Return a helper that inserts a tenant row under the correct RLS context."""

    async def _seed(tenant_id: uuid.UUID, name: str = "Tenant A") -> None:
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

    return _seed


@pytest.fixture
async def pg_pool(pg_env):
    if asyncpg is None:
        pytest.skip("asyncpg is not installed; skipping database-backed integration tests")
    pool = await asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=5)
    try:
        yield pool
    finally:
        await pool.close()
