"""Tenant isolation under RLS, connected as the non-superuser ``dibaso_app``."""

import uuid

import asyncpg
import pytest
from alembic import command

_BANK_INSERTS = {
    "bank_account": "INSERT INTO mdm.bank_account "
    "(tenant_id, bank_account_id, country_code, iban_masked) "
    "VALUES ($1, gen_random_uuid(), 'DE', 'DE**01')",
    "party_bank_account": "INSERT INTO mdm.party_bank_account "
    "(tenant_id, party_bank_account_id, party_id, bank_account_id, role_scope, usage_type) "
    "VALUES ($1, gen_random_uuid(), gen_random_uuid(), gen_random_uuid(), 'CUSTOMER', 'COLLECTION')",
    "direct_debit_mandate": "INSERT INTO mdm.direct_debit_mandate "
    "(tenant_id, mandate_id, party_bank_account_id, scheme, mandate_reference) "
    "VALUES ($1, gen_random_uuid(), gen_random_uuid(), 'SEPA_CORE', 'M-1')",
    "payment_provider_link": "INSERT INTO mdm.payment_provider_link "
    "(tenant_id, provider_link_id, provider) VALUES ($1, gen_random_uuid(), 'PAYPAL')",
    "bank_reconciliation_profile": "INSERT INTO mdm.bank_reconciliation_profile "
    "(tenant_id, reconciliation_profile_id, statement_format) "
    "VALUES ($1, gen_random_uuid(), 'CAMT053')",
}
_BANK_TENANTS = """
SELECT 'bank_account' AS t, tenant_id FROM mdm.bank_account
UNION ALL SELECT 'party_bank_account', tenant_id FROM mdm.party_bank_account
UNION ALL SELECT 'direct_debit_mandate', tenant_id FROM mdm.direct_debit_mandate
UNION ALL SELECT 'payment_provider_link', tenant_id FROM mdm.payment_provider_link
UNION ALL SELECT 'bank_reconciliation_profile', tenant_id FROM mdm.bank_reconciliation_profile
"""


@pytest.mark.integration
@pytest.mark.asyncio
async def test_postgres_rls_enforces_tenant_isolation(pg_env):
    tenant_a = uuid.uuid4()
    tenant_b = uuid.uuid4()

    item_a = "ITEM-A"
    item_b = "ITEM-B"

    conn = await asyncpg.connect(pg_env.app_dsn)
    try:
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

        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        rows = await conn.fetch("SELECT sku FROM core.items ORDER BY sku")
        assert [r["sku"] for r in rows] == ["SKU-A"]

        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_b))
        rows = await conn.fetch("SELECT sku FROM core.items ORDER BY sku")
        assert [r["sku"] for r in rows] == ["SKU-B"]

    finally:
        await conn.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_runtime_roles_after_migrations(pg_env, alembic_cfg):
    command.upgrade(alembic_cfg, "head")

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


@pytest.mark.integration
@pytest.mark.asyncio
async def test_bank_tables_are_tenant_isolated(pg_env, alembic_cfg, migrated_pool):
    tenant_a, tenant_b = uuid.uuid4(), uuid.uuid4()
    conn = await asyncpg.connect(pg_env.app_dsn)
    try:
        for tenant in (tenant_a, tenant_b):
            await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant))
            for insert in _BANK_INSERTS.values():
                await conn.execute(insert, tenant)
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        seen = {(r["t"], r["tenant_id"]) for r in await conn.fetch(_BANK_TENANTS)}
        assert seen == {(table, tenant_a) for table in _BANK_INSERTS}
        for insert in _BANK_INSERTS.values():
            with pytest.raises(asyncpg.InsufficientPrivilegeError, match="row-level security"):
                await conn.execute(insert, tenant_b)
        await conn.execute("SELECT set_config('app.tenant_id', '', false)")
        assert await conn.fetch(_BANK_TENANTS) == []
    finally:
        await conn.close()

    command.downgrade(alembic_cfg, "0018")
    tables = list(_BANK_INSERTS)
    assert (
        await migrated_pool.fetchval(
            "SELECT count(*) FROM pg_class "
            "WHERE relnamespace = 'mdm'::regnamespace AND relname = ANY($1) AND relrowsecurity",
            tables,
        )
        == 0
    )
    assert (
        await migrated_pool.fetchval(
            "SELECT count(*) FROM pg_policies WHERE schemaname = 'mdm' AND tablename = ANY($1)",
            tables,
        )
        == 0
    )


@pytest.mark.integration
async def test_street_alias_is_tenant_isolated(pg_env, alembic_cfg, migrated_pool):
    insert = (
        "INSERT INTO mdm.street_alias (tenant_id, country, alias_key, ref_street_id, created_by)"
        " VALUES ($1, 'CH', 'STREET:RODANO', '10115978', 'steward')"
    )
    tenant_a, tenant_b = uuid.uuid4(), uuid.uuid4()
    conn = await asyncpg.connect(pg_env.app_dsn)
    try:
        for tenant in (tenant_a, tenant_b):
            await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant))
            await conn.execute(insert, tenant)
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        assert await conn.fetch("SELECT tenant_id FROM mdm.street_alias") == [(tenant_a,)]
        with pytest.raises(asyncpg.InsufficientPrivilegeError, match="row-level security"):
            await conn.execute(insert, uuid.uuid4())
    finally:
        await conn.close()

    command.downgrade(alembic_cfg, "0020")
    assert await migrated_pool.fetchval("SELECT to_regclass('mdm.street_alias')") is None
