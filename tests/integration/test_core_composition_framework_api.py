from __future__ import annotations

from pathlib import Path

import httpx
import pytest
from alembic import command
from alembic.config import Config

try:  # pragma: no cover - optional integration dependency
    import asyncpg  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    asyncpg = None  # type: ignore[assignment]

import core_api.main as core_main
from dibaso_composition.api import set_pool as set_composition_pool

try:  # pragma: no cover - optional integration dependency
    from dibaso_testkit.postgres_env import PostgresTestEnvFactory  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    PostgresTestEnvFactory = None  # type: ignore[assignment]


_PLAN_HEADERS = {
    "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
    "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
    "x-dibaso-roles": "tenant_user,extension_admin",
}


@pytest.mark.asyncio
async def test_extensions_plan_endpoint_returns_bundle_plan(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/extensions/plan",
            headers=_PLAN_HEADERS,
            json={"bundle_id": "customer-master-data-pack"},
        )
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["bundle_id"] == "customer-master-data-pack"
    assert payload["bundle_version"] == "1.0.0"
    assert payload["selected_extension_refs"] == [
        {"extension_id": "customer-notes", "version": "1.0.0"},
        {"extension_id": "customer-linkedin-profile", "version": "1.0.0"},
        {"extension_id": "party-bank-accounts", "version": "1.0.0"},
    ]
    assert payload["resolved_order"] == [
        "customer-notes",
        "customer-linkedin-profile",
        "party-bank-accounts",
    ]
    assert payload["requires_hitl"] is True
    assert payload["migration_plan"]["zero_downtime_eligible"] is True


@pytest.mark.integration
@pytest.mark.asyncio
async def test_extensions_activate_endpoint_persists_plan_snapshot_and_activation(
    monkeypatch,
) -> None:
    if asyncpg is None or PostgresTestEnvFactory is None:
        pytest.skip("Integration dependencies not installed")

    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    factory = PostgresTestEnvFactory(
        initdb_dir=(Path(__file__).resolve().parents[2] / "infra" / "postgres" / "initdb"),
        include_seed_sql=False,
    )
    await factory.astart()
    try:
        async with factory.isolated_db() as env:
            repo_root = Path(__file__).resolve().parents[2]
            cfg = Config(str(repo_root / "apps" / "core_api" / "alembic.ini"))
            cfg.set_main_option("script_location", str(repo_root / "apps" / "core_api" / "alembic"))
            monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", env.dsn)
            command.upgrade(cfg, "head")
            pool = await asyncpg.create_pool(dsn=env.dsn, min_size=1, max_size=2)
            try:
                set_composition_pool(pool)
                transport = httpx.ASGITransport(app=core_main.app)
                async with httpx.AsyncClient(
                    transport=transport, base_url="http://testserver"
                ) as client:
                    resp = await client.post(
                        "/v1/extensions/activate",
                        headers=_PLAN_HEADERS,
                        json={
                            "bundle_id": "customer-master-data-pack",
                            "tenant_id": "00000000-0000-0000-0000-000000000002",
                            "activated_by": "00000000-0000-0000-0000-000000000099",
                        },
                    )
                assert resp.status_code == 200, resp.text
                payload = resp.json()
                assert payload["activation"]["requires_hitl"] is True
                assert payload["activation"]["status"] == "IN_APPROVAL"
                assert payload["activation"]["activation_recorded"] is True
                assert payload["activation"]["applied_to_runtime"] is False
                assert payload["activation"]["migrations_executed"] is False
                assert payload["activation"]["tests_enqueued"] >= 4

                async with pool.acquire() as conn:
                    plan_count = await conn.fetchval("SELECT count(*) FROM platform.extension_plan")
                    snap_count = await conn.fetchval(
                        "SELECT count(*) FROM platform.extension_snapshot"
                    )
                    act_count = await conn.fetchval(
                        "SELECT count(*) FROM platform.extension_activation"
                    )
                    test_run_count = await conn.fetchval(
                        "SELECT count(*) FROM platform.extension_test_run"
                    )
                    activation_status, tenant_id, activated_by = await conn.fetchrow(
                        "SELECT status, tenant_id::text, activated_by::text"
                        " FROM platform.extension_activation LIMIT 1"
                    )
                assert plan_count == 1
                assert snap_count == 1
                assert act_count == 1
                assert test_run_count >= 4
                assert activation_status == "IN_APPROVAL"
                assert tenant_id == _PLAN_HEADERS["x-dibaso-tenant-id"]
                assert activated_by == _PLAN_HEADERS["x-dibaso-principal-id"]
            finally:
                await pool.close()
    finally:
        factory.stop()
