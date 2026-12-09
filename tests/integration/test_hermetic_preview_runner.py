"""Integration test for the hermetic preview runner (plan 165 G2).

Proves the disposable schema + tenant lifecycle against a real Postgres and
that RLS isolates one preview tenant's rows from another. Uses the standard
``pg_env`` testcontainer fixture (skips only when Docker is unavailable, like
every other integration test in this repo).
"""

from __future__ import annotations

import pytest
from dibaso_composition.preview import HermeticPreviewRunner
from dibaso_composition.preview.contract import PASSED, SKIPPED, ScenarioResult

pytestmark = pytest.mark.integration


async def test_preview_disposable_schema_and_tenant_lifecycle(pg_env):
    conn = await pg_env.connect()
    try:
        runner = HermeticPreviewRunner(conn)
        await runner.provision()

        # Disposable schema exists.
        exists = await conn.fetchval(
            "SELECT count(*)::int FROM information_schema.schemata WHERE schema_name = $1",
            runner.schema_name,
        )
        assert exists == 1

        seeded = await runner.seed_synthetic_parties(3)
        assert seeded == 3
        assert (
            await conn.fetchval(
                "SELECT count(*)::int FROM mdm.party WHERE tenant_id = $1::uuid", runner.tenant_id
            )
            == 3
        )

        await runner.teardown()

        # Schema dropped, tenant rows removed.
        exists_after = await conn.fetchval(
            "SELECT count(*)::int FROM information_schema.schemata WHERE schema_name = $1",
            runner.schema_name,
        )
        assert exists_after == 0
        tenant_rows = await conn.fetchval(
            "SELECT count(*)::int FROM platform.tenant WHERE tenant_id = $1::uuid",
            runner.tenant_id,
        )
        assert tenant_rows == 0
    finally:
        await conn.close()


async def test_preview_tenant_isolation_under_rls(pg_env):
    conn = await pg_env.connect()
    try:
        runner_a = HermeticPreviewRunner(conn)
        runner_b = HermeticPreviewRunner(conn)
        await runner_a.provision()
        await runner_b.provision()
        await runner_a.seed_synthetic_parties(2)
        await runner_b.seed_synthetic_parties(5)

        # Operate as the non-owner role so RLS is enforced.
        await conn.execute("SET ROLE dibaso_app")
        try:
            await conn.execute("SELECT set_config('app.tenant_id', $1, false)", runner_a.tenant_id)
            visible_a = await conn.fetchval("SELECT count(*)::int FROM mdm.party")
            assert visible_a == 2

            await conn.execute("SELECT set_config('app.tenant_id', $1, false)", runner_b.tenant_id)
            visible_b = await conn.fetchval("SELECT count(*)::int FROM mdm.party")
            assert visible_b == 5
        finally:
            await conn.execute("RESET ROLE")

        await runner_a.teardown()
        await runner_b.teardown()
    finally:
        await conn.close()


async def test_preview_evidence_required_mode_gates_promotion(pg_env):
    conn = await pg_env.connect()
    try:
        runner = HermeticPreviewRunner(conn)
        await runner.provision()
        await runner.seed_synthetic_parties(1)

        passing = runner.build_evidence(
            snapshot_id="snap-1",
            activated_extensions=["party-bank-accounts"],
            scenario_results=[
                ScenarioResult("bank-accounts-tab-de", "party-bank-accounts", PASSED)
            ],
            conformance={"i18n": True, "rls": True},
            row_counts={"mdm.party": 1},
        )
        assert passing.passed
        assert passing.evidence.snapshot_id == "snap-1"

        failing = runner.build_evidence(
            snapshot_id="snap-1",
            activated_extensions=["party-bank-accounts"],
            scenario_results=[
                ScenarioResult("bank-accounts-tab-de", "party-bank-accounts", SKIPPED)
            ],
            conformance={"i18n": True},
        )
        assert not failing.passed
        assert failing.evidence.failures

        await runner.teardown()
    finally:
        await conn.close()


async def test_preview_tenant_setting_does_not_outlive_the_call(pg_env):
    conn = await pg_env.connect()
    try:
        runner = HermeticPreviewRunner(conn)
        await runner.provision()
        await runner.seed_synthetic_parties(1)
        leaked = await conn.fetchval("SELECT current_setting('app.tenant_id', true)")
        await runner.teardown()
        assert leaked != runner.tenant_id
        assert (
            await conn.fetchval("SELECT current_setting('app.tenant_id', true)") != runner.tenant_id
        )
    finally:
        await conn.close()
