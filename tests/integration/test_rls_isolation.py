import uuid

import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_postgres_rls_enforces_tenant_isolation(pg_env):
    tenant_a = uuid.uuid4()
    tenant_b = uuid.uuid4()

    item_a = "ITEM-A"
    item_b = "ITEM-B"

    conn = await pg_env.connect()
    try:
        # Switch to the non-superuser app role. Without this, Postgres
        # bypasses RLS for the bootstrap superuser/owner and the test
        # cannot demonstrate tenant isolation. The role is created by
        # infra/postgres/initdb/01_base.sql + 99_grants.sql.
        await conn.execute("SET ROLE dibaso_app")
        # Seed tenant A (RLS requires app.tenant_id to match the row tenant_id)
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_a,
            uuid.uuid4(),
            "Tenant A",
        )
        await conn.execute(
            "INSERT INTO core.items(tenant_id, item_id, sku, description) VALUES($1, $2, $3, $4)",
            tenant_a,
            item_a,
            "SKU-A",
            "Item A",
        )

        # Seed tenant B
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_b))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_b,
            uuid.uuid4(),
            "Tenant B",
        )
        await conn.execute(
            "INSERT INTO core.items(tenant_id, item_id, sku, description) VALUES($1, $2, $3, $4)",
            tenant_b,
            item_b,
            "SKU-B",
            "Item B",
        )

        # Tenant A context
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        rows = await conn.fetch("SELECT sku FROM core.items ORDER BY sku")
        assert [r["sku"] for r in rows] == ["SKU-A"]

        # Tenant B context
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_b))
        rows = await conn.fetch("SELECT sku FROM core.items ORDER BY sku")
        assert [r["sku"] for r in rows] == ["SKU-B"]

    finally:
        await conn.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_roles_after_migrations(pg_env, monkeypatch):
    from pathlib import Path

    from alembic import command
    from alembic.config import Config

    root = Path(__file__).resolve().parents[2]
    cfg = Config(str(root / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(root / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    command.upgrade(cfg, "head")

    tenant_a, tenant_b = uuid.uuid4(), uuid.uuid4()
    conn = await pg_env.connect()
    try:
        for tenant in (tenant_a, tenant_b):
            await conn.execute(
                "INSERT INTO platform.extension_activation "
                "(activation_id, tenant_id, bundle_id, bundle_version, plan_id) "
                "VALUES ($1, $2, 'b', '1.0.0', $1)",
                uuid.uuid4(),
                tenant,
            )
        await conn.execute("SET ROLE dibaso_app")
        assert await conn.fetch("SELECT 1 FROM workflow.biz_workflow_run") == []
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        seen = await conn.fetch("SELECT tenant_id FROM platform.extension_activation")
        assert [r["tenant_id"] for r in seen] == [tenant_a]
        await conn.execute("RESET ROLE")
        await conn.execute("SET ROLE dibaso_worker")
        assert await conn.fetchval("SELECT count(*) FROM platform.extension_activation") == 2
    finally:
        await conn.close()
