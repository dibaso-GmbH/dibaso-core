"""Integration tests for the extension activation runner (B2).

These tests verify the full activation lifecycle:
- migrations are executed
- test suite gates activation
- snapshot is published
- state transitions are recorded (PENDING_REVIEW → APPLYING → ACTIVE/FAILED)

Requires: a running PostgreSQL instance with the platform schema.
Uses: dibaso_testkit disposable Postgres environments when available.
"""

from __future__ import annotations

import uuid

import pytest

try:
    from dibaso_testkit.postgres_env import PostgresEnvFactory

    HAS_TESTKIT = True
except Exception:
    HAS_TESTKIT = False

try:
    import asyncpg

    HAS_ASYNCPG = True
except Exception:
    HAS_ASYNCPG = False

from dibaso_composition.activator import (
    ActivationStatus,
    activate_bundle,
    build_plan,
    execute_activation,
)
from dibaso_composition.models import ActivationPlan, EffectiveSnapshot

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not HAS_ASYNCPG, reason="asyncpg not available"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_test_plan() -> ActivationPlan:
    """Create a minimal ActivationPlan for testing."""
    return ActivationPlan(
        plan_id=str(uuid.uuid4()),
        bundle_id="test-bundle",
        bundle_version="1.0.0",
        selected_extensions=["ext-a"],
        selected_extension_refs=[{"extension_id": "ext-a", "version": "1.0.0"}],
        resolved_order=["ext-a"],
        hard_conflicts=[],
        soft_collisions=[],
        migration_plan={
            "items": [
                {
                    "extension_id": "ext-a",
                    "extension_version": "1.0.0",
                    "file": "001_create_ext_a.sql",
                    "classification": "ADDITIVE_SAFE",
                }
            ],
            "zero_downtime_eligible": True,
        },
        test_plan={
            "standard_suite": [],
            "extension_tests": [],
            "all_tests_must_pass": True,
        },
        snapshot=EffectiveSnapshot(
            entity_patches=[],
            ui_diffs=[],
            mcp_diffs=[],
            security={},
            hash="testhash",
        ),
        requires_hitl=False,
        auto_promote_eligible=True,
    )


_PLATFORM_SCHEMA_SQL = """
CREATE SCHEMA IF NOT EXISTS platform;

CREATE TABLE IF NOT EXISTS platform.extension_plan(
    plan_id UUID PRIMARY KEY,
    bundle_id TEXT NOT NULL,
    bundle_version TEXT,
    resolved_order JSONB,
    conflicts_json JSONB,
    migration_plan_json JSONB,
    test_plan_json JSONB,
    effective_metadata_hash TEXT
);

CREATE TABLE IF NOT EXISTS platform.extension_snapshot(
    snapshot_id UUID PRIMARY KEY,
    bundle_id TEXT NOT NULL,
    bundle_version TEXT,
    entity_snapshot_json JSONB,
    ui_snapshot_json JSONB,
    mcp_snapshot_json JSONB,
    security_snapshot_json JSONB,
    hash TEXT,
    is_active BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS platform.extension_test_run(
    test_run_id UUID PRIMARY KEY,
    plan_id UUID,
    suite_name TEXT,
    status TEXT,
    results_json JSONB
);

CREATE TABLE IF NOT EXISTS platform.extension_activation(
    activation_id UUID PRIMARY KEY,
    tenant_id UUID,
    bundle_id TEXT NOT NULL,
    bundle_version TEXT,
    status TEXT NOT NULL DEFAULT 'PENDING_REVIEW',
    activated_by UUID,
    plan_id UUID,
    snapshot_id UUID
);
"""

_EXT_A_SQL = "CREATE TABLE IF NOT EXISTS ext_a_data (id SERIAL PRIMARY KEY, name TEXT);"


class _PassingSuiteResult:
    passed = True

    def to_dict(self):
        return {"passed": True, "total": 1, "passed_count": 1}


class _FailingSuiteResult:
    passed = False

    def to_dict(self):
        return {"passed": False, "total": 1, "failed_count": 1}


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


@pytest.mark.skipif(not HAS_TESTKIT, reason="dibaso_testkit not installed")
class TestActivationRunnerWithDB:
    """Tests that require a live disposable Postgres."""

    @pytest.fixture(autouse=True)
    async def _setup_db(self):
        factory = PostgresEnvFactory()
        self.env = await factory.isolated_db()
        self.conn = await asyncpg.connect(dsn=self.env.dsn)
        await self.conn.execute(_PLATFORM_SCHEMA_SQL)
        yield
        await self.conn.close()

    @pytest.mark.asyncio
    async def test_activation_runs_migrations(self):
        """B2-T1: activation executes migrations and sets migrations_executed=True."""
        plan = _make_test_plan()
        activation = await activate_bundle(self.conn, plan)
        assert activation["migrations_executed"] is False

        result = await execute_activation(
            self.conn,
            plan,
            activation,
            sql_loader={"001_create_ext_a.sql": _EXT_A_SQL},
            suite_runner=lambda _p: _PassingSuiteResult(),
        )
        assert result["migrations_executed"] is True
        assert result["status"] == ActivationStatus.ACTIVE.value
        assert result["applied_to_runtime"] is True

    @pytest.mark.asyncio
    async def test_activation_blocked_by_test_failure(self):
        """B2-T2: activation fails if suite runner reports failure."""
        plan = _make_test_plan()
        activation = await activate_bundle(self.conn, plan)

        result = await execute_activation(
            self.conn,
            plan,
            activation,
            sql_loader={"001_create_ext_a.sql": _EXT_A_SQL},
            suite_runner=lambda _p: _FailingSuiteResult(),
        )
        assert result["status"] == ActivationStatus.FAILED.value
        assert result["tests_passed"] is False
        assert result["snapshot_published"] is False
        assert result["applied_to_runtime"] is False

    @pytest.mark.asyncio
    async def test_snapshot_published(self):
        """B2-T3: snapshot is published after successful activation."""
        plan = _make_test_plan()
        activation = await activate_bundle(self.conn, plan)

        result = await execute_activation(
            self.conn,
            plan,
            activation,
            sql_loader={"001_create_ext_a.sql": _EXT_A_SQL},
            suite_runner=lambda _p: _PassingSuiteResult(),
        )
        assert result["snapshot_published"] is True

        # Verify snapshot is marked active in DB
        row = await self.conn.fetchrow(
            "SELECT is_active FROM platform.extension_snapshot WHERE snapshot_id = $1::uuid",
            activation["snapshot_id"],
        )
        assert row is not None
        assert row["is_active"] is True

    @pytest.mark.asyncio
    async def test_state_transitions_recorded(self):
        """B2-T4: activation state transitions are persisted."""
        plan = _make_test_plan()
        activation = await activate_bundle(self.conn, plan)

        await execute_activation(
            self.conn,
            plan,
            activation,
            sql_loader={"001_create_ext_a.sql": _EXT_A_SQL},
            suite_runner=lambda _p: _PassingSuiteResult(),
        )

        row = await self.conn.fetchrow(
            "SELECT status FROM platform.extension_activation WHERE activation_id = $1::uuid",
            activation["activation_id"],
        )
        assert row is not None
        assert row["status"] == ActivationStatus.ACTIVE.value


# ---------------------------------------------------------------------------
# Unit-style tests (no DB required)
# ---------------------------------------------------------------------------


class TestActivationPlanConstruction:
    """Verify that build_plan creates valid activation plans."""

    def test_build_plan_returns_activation_plan(self):
        plan = build_plan("customer-master-data-pack")
        assert isinstance(plan, ActivationPlan)
        assert plan.bundle_id == "customer-master-data-pack"
        assert len(plan.selected_extensions) > 0

    def test_plan_has_migration_plan(self):
        plan = build_plan("customer-master-data-pack")
        assert "items" in plan.migration_plan
        assert "zero_downtime_eligible" in plan.migration_plan

    def test_plan_has_test_plan(self):
        plan = build_plan("customer-master-data-pack")
        assert "standard_suite" in plan.test_plan
        assert "all_tests_must_pass" in plan.test_plan
