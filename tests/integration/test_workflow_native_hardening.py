"""Integration tests for the native workflow hardening (N0/N2/N6/N9).

Require Docker (``pg_env``) + Alembic. Apply migration 0008 and exercise the
event-key idempotency guard, ``materialize_next_tasks`` progression, and the
cancellation gate.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

alembic = pytest.importorskip("alembic")
asyncpg = pytest.importorskip("asyncpg")

import yaml
from alembic import command
from alembic.config import Config
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.dsl import RetryPolicy
from dibaso_workflows.contracts.engine import format_event_key
from dibaso_workflows.contracts.statuses import TaskStatus
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    emit_run_event,
    fail_task,
    heartbeat_task_attempt,
    is_run_cancellation_requested,
    materialize_next_tasks,
    request_run_cancellation,
    start_task_attempt,
    sweep_stuck_heartbeats,
)

pytest_plugins = ["dibaso_workflows.testing"]

_LINEAR_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "step_1",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "step_2",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "step_3",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "step_1", "to_node": "step_2"},
            {"from_node": "step_2", "to_node": "step_3"},
        ],
    }
)


def _ctx(tenant_id: uuid.UUID) -> SecurityContext:
    return SecurityContext(
        subject="test",
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )


@pytest.fixture
async def migrated_pg(pg_env, monkeypatch):
    """Apply ``alembic upgrade head`` to the isolated DB, return (env, pool)."""
    repo_root = Path(__file__).resolve().parents[2]
    cfg = Config(str(repo_root / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(repo_root / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    command.upgrade(cfg, "head")

    pool = await asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4)
    try:
        yield pg_env, pool
    finally:
        await pool.close()


async def _seed_run(pool, tenant_id: uuid.UUID) -> tuple[uuid.UUID, uuid.UUID]:
    ctx = _ctx(tenant_id)
    workflow_id = uuid.uuid4()
    run_id = uuid.uuid4()
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) "
            "VALUES($1, $2, $3) ON CONFLICT DO NOTHING",
            tenant_id,
            uuid.uuid4(),
            "T",
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_definition "
            "(tenant_id, workflow_id, slug, version, version_ordinal, "
            " enabled, definition_yaml, definition_hash, source_kind, created_by) "
            "VALUES ($1, $2, 'lin', '1', 1, true, $3, 'h', 'CORE', 't')",
            tenant_id,
            workflow_id,
            _LINEAR_YAML,
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_run "
            "(tenant_id, run_id, workflow_id, slug, version, status, trigger_kind, created_by) "
            "VALUES ($1, $2, $3, 'lin', '1', 'RUNNING', 'MANUAL', 't')",
            tenant_id,
            run_id,
            workflow_id,
        )
    return workflow_id, run_id


async def _seed_tasks(pool, tenant_id, run_id, policies: dict) -> dict:
    async with rls_connection(pool, _ctx(tenant_id)) as conn:
        return {
            key: await conn.fetchval(
                "INSERT INTO workflow.biz_task_instance "
                "(tenant_id, run_id, node_key, status, actor_kind, retry_policy_json, created_by) "
                "VALUES ($1, $2, $3, 'QUEUED', 'SYSTEM', $4, 't') RETURNING task_id",
                tenant_id,
                run_id,
                f"n{key}",
                policy,
            )
            for key, policy in policies.items()
        }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0008_adds_native_engine_columns(migrated_pg):
    pg_env, _ = migrated_pg
    conn = await pg_env.connect()
    try:
        run_cols = {
            r["column_name"]
            for r in await conn.fetch(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema='workflow' AND table_name='biz_workflow_run'"
            )
        }
        for required in (
            "runtime",
            "interpreter_version",
            "cancellation_requested_at",
            "cancellation_requested_by",
        ):
            assert required in run_cols, f"missing {required}"

        task_cols = {
            r["column_name"]
            for r in await conn.fetch(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema='workflow' AND table_name='biz_task_instance'"
            )
        }
        assert "cancel_requested" in task_cols

        attempt_cols = {
            r["column_name"]
            for r in await conn.fetch(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema='workflow' AND table_name='biz_task_attempt'"
            )
        }
        assert "last_heartbeat_at" in attempt_cols
        assert "heartbeat_timeout_seconds" in attempt_cols

        event_cols = {
            r["column_name"]
            for r in await conn.fetch(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema='workflow' AND table_name='biz_run_event'"
            )
        }
        for required in ("event_key", "source_engine", "node_key", "attempt_no"):
            assert required in event_cols, f"missing {required}"

        idxs = {
            r["indexname"]
            for r in await conn.fetch(
                "SELECT indexname FROM pg_indexes WHERE schemaname='workflow'"
            )
        }
        assert "uq_biz_run_event_event_key" in idxs
    finally:
        await conn.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_event_key_idempotency_drops_duplicate(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)

    ek = format_event_key(run_id, "step_1", 0, "TASK_QUEUED")
    first = await emit_run_event(
        pool,
        ctx,
        tenant_id=tenant_id,
        run_id=run_id,
        event_type="TASK_QUEUED",
        event_key=ek,
        node_key="step_1",
        attempt_no=0,
    )
    second = await emit_run_event(
        pool,
        ctx,
        tenant_id=tenant_id,
        run_id=run_id,
        event_type="TASK_QUEUED",
        event_key=ek,
        node_key="step_1",
        attempt_no=0,
    )
    assert first is not None
    assert second is None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_materialize_next_tasks_progresses_linear_dag(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_LINEAR_YAML)

    inserted = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    assert inserted == ["step_1"]

    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status='COMPLETED' "
            "WHERE run_id = $1 AND node_key = 'step_1'",
            run_id,
        )
    inserted = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    assert inserted == ["step_2"]

    inserted = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    assert inserted == []


@pytest.mark.integration
@pytest.mark.asyncio
async def test_cancellation_blocks_new_task_materialization(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_LINEAR_YAML)

    requested = await request_run_cancellation(pool, ctx, run_id, actor="test")
    assert requested is True
    assert await is_run_cancellation_requested(pool, ctx, run_id) is True
    assert await request_run_cancellation(pool, ctx, run_id) is False

    inserted = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    assert inserted == []


@pytest.mark.integration
@pytest.mark.asyncio
async def test_concurrent_claimers_never_share_a_task(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    queued = list((await _seed_tasks(pool, tenant_id, run_id, dict.fromkeys(range(10)))).values())

    claims = await asyncio.gather(*(claim_ready_tasks(pool, ctx, limit=4) for _ in range(5)))
    claimed = [t["task_id"] for c in claims for t in c]
    assert sorted(claimed) == sorted(queued)
    assert await claim_ready_tasks(pool, ctx, limit=10) == []


@pytest.mark.integration
@pytest.mark.asyncio
async def test_fail_task_retries_with_the_stored_policy(migrated_pg, native_time_skipping):
    _, pool = migrated_pg
    clock, jitter = native_time_skipping
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    tasks = await _seed_tasks(pool, tenant_id, run_id, {"r": RetryPolicy().model_dump_json()})
    await start_task_attempt(pool, ctx, task_id=tasks["r"], tenant_id=tenant_id)

    status = await fail_task(pool, ctx, tasks["r"], "boom", clock=clock, jitter=jitter)

    assert status == TaskStatus.RETRY_WAIT
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            "SELECT status, retry_at FROM workflow.biz_task_instance WHERE task_id = $1", tasks["r"]
        )
    assert (row["status"], row["retry_at"]) == ("RETRY_WAIT", clock.now() + timedelta(seconds=5))


@pytest.mark.integration
@pytest.mark.asyncio
async def test_heartbeat_sweep_fails_or_retries_stuck_tasks(migrated_pg, native_time_skipping):
    _, pool = migrated_pg
    clock, _ = native_time_skipping
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    policy = RetryPolicy().model_dump_json()
    tasks = await _seed_tasks(
        pool, tenant_id, run_id, {"dead": None, "retry": policy, "alive": None, "waiting": None}
    )
    attempts = {
        key: (await start_task_attempt(pool, ctx, task_id=task_id, tenant_id=tenant_id))[
            "attempt_id"
        ]
        for key, task_id in tasks.items()
    }
    clock.advance((datetime.now(UTC) - clock.now()).total_seconds() + 400)
    await heartbeat_task_attempt(pool, ctx, attempts["alive"], clock=clock)
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status = 'WAITING_APPROVAL' WHERE task_id = $1",
            tasks["waiting"],
        )

    swept = await sweep_stuck_heartbeats(pool, ctx, clock=clock)

    assert {r["task_id"]: r["status"] for r in swept} == {
        tasks["dead"]: TaskStatus.FAILED,
        tasks["retry"]: TaskStatus.RETRY_WAIT,
    }
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(
            "SELECT t.node_key, t.status, a.status AS attempt_status, t.last_error "
            "FROM workflow.biz_task_instance t JOIN workflow.biz_task_attempt a USING (task_id) "
            "WHERE t.run_id = $1",
            run_id,
        )
    assert {r["node_key"]: (r["status"], r["attempt_status"]) for r in rows} == {
        "ndead": ("FAILED", "FAILED"),
        "nretry": ("RETRY_WAIT", "FAILED"),
        "nalive": ("RUNNING", "RUNNING"),
        "nwaiting": ("WAITING_APPROVAL", "RUNNING"),
    }
    assert await sweep_stuck_heartbeats(pool, ctx, clock=clock) == []
