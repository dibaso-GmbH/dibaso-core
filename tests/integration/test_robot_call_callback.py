"""Integration test for plan 170 I1 — robot_call callback resume + safety.

Drives a ``robot_call`` task to WAITING_CALLBACK (in-process, like the worker),
then resumes it via the signed callback endpoint. Verifies the sequence-token
guard (out-of-order/stale callbacks 409) and the authorized operator override.

Requires Docker (``pg_env``) + Alembic.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest

alembic = pytest.importorskip("alembic")
asyncpg = pytest.importorskip("asyncpg")

import yaml
from alembic import command
from alembic.config import Config
from core_api.workflow_api import robot_callback, set_pool
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.api import TaskCallbackRequest
from dibaso_workflows.executors import get_executor
from dibaso_workflows.executors.robot_call import reset_robot_dispatcher
from dibaso_workflows.scheduler import materialize_next_tasks, start_task_attempt

_ROBOT_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "pick",
                "task_kind": "robot_call",
                "actor_kind": "ROBOT",
                "input_mapping": {"target": "arm1", "action": "pick"},
            },
            {
                "node_type": "task",
                "node_key": "finish",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "pick", "to_node": "finish"},
        ],
    }
)


def _ctx(tenant_id: uuid.UUID, *, roles=("agent_identity",)) -> SecurityContext:
    return SecurityContext(
        subject="test",
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset(roles),
        claims={},
    )


@pytest.fixture
async def migrated_pg(pg_env, monkeypatch):
    repo_root = Path(__file__).resolve().parents[2]
    cfg = Config(str(repo_root / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(repo_root / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    command.upgrade(cfg, "head")
    pool = await asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4)
    set_pool(pool)
    reset_robot_dispatcher()
    try:
        yield pg_env, pool
    finally:
        await pool.close()


async def _seed_run(pool, tenant_id: uuid.UUID) -> uuid.UUID:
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
            "VALUES ($1, $2, 'robot', '1', 1, true, $3, 'h', 'CORE', 't')",
            tenant_id,
            workflow_id,
            _ROBOT_YAML,
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_run "
            "(tenant_id, run_id, workflow_id, slug, version, status, "
            " trigger_kind, input_json, created_by) "
            "VALUES ($1, $2, $3, 'robot', '1', 'RUNNING', 'MANUAL', $4, 't')",
            tenant_id,
            run_id,
            workflow_id,
            json.dumps({"robot_proxy_url": "http://proxy.local"}),
        )
    return run_id


async def _drive_to_waiting_callback(pool, ctx, run_id, tenant_id, compiled):
    """Materialize + execute the robot_call task in-process like the worker."""
    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    async with rls_connection(pool, ctx) as conn:
        task = await conn.fetchrow(
            "SELECT task_id, node_key, attempt, input_json FROM workflow.biz_task_instance "
            "WHERE run_id=$1 AND node_key='pick' AND status='QUEUED'",
            run_id,
        )
    assert task is not None
    await start_task_attempt(
        pool, ctx, task_id=task["task_id"], tenant_id=tenant_id, executor_id="t"
    )
    executor = get_executor("robot_call")
    result = await executor.execute(dict(task), {}, {}, pool, ctx)
    assert result.waiting_status == "WAITING_CALLBACK"
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status='WAITING_CALLBACK', "
            "output_json=$2 WHERE task_id=$1",
            task["task_id"],
            json.dumps(result.output_json),
        )
    return task["task_id"], result.output_json["sequence_token"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_valid_callback_completes_and_resumes(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_ROBOT_YAML)
    run_id = await _seed_run(pool, tenant_id)

    task_id, token = await _drive_to_waiting_callback(pool, ctx, run_id, tenant_id, compiled)

    res = await robot_callback(
        task_id,
        TaskCallbackRequest(sequence_token=token, kind="result", output_json={"placed": True}),
        ctx=ctx,
        pool=pool,
    )
    assert res["status"] == "COMPLETED"

    async with rls_connection(pool, ctx) as conn:
        pick_status = await conn.fetchval(
            "SELECT status FROM workflow.biz_task_instance WHERE run_id=$1 AND node_key='pick'",
            run_id,
        )
        finish = await conn.fetchrow(
            "SELECT status FROM workflow.biz_task_instance WHERE run_id=$1 AND node_key='finish'",
            run_id,
        )
    assert pick_status == "COMPLETED"
    # The downstream task was materialized when the callback resumed the DAG.
    assert finish is not None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_stale_sequence_token_is_rejected(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_ROBOT_YAML)
    run_id = await _seed_run(pool, tenant_id)

    task_id, _token = await _drive_to_waiting_callback(pool, ctx, run_id, tenant_id, compiled)

    with pytest.raises(AppError, match="WF_ROBOT_CALLBACK_CONFLICT"):
        await robot_callback(
            task_id,
            TaskCallbackRequest(sequence_token="stale-token", kind="result"),
            ctx=ctx,
            pool=pool,
        )
    # Task remains waiting (no stale resume).
    async with rls_connection(pool, ctx) as conn:
        status = await conn.fetchval(
            "SELECT status FROM workflow.biz_task_instance WHERE task_id=$1", task_id
        )
    assert status == "WAITING_CALLBACK"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_operator_override_forces_completion(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_ROBOT_YAML)
    run_id = await _seed_run(pool, tenant_id)

    task_id, _token = await _drive_to_waiting_callback(pool, ctx, run_id, tenant_id, compiled)

    # Authorized operator overrides with a deliberately wrong token (hardware
    # emergency): the sequence-token guard is bypassed.
    op_ctx = _ctx(tenant_id, roles=("robot_operator",))
    res = await robot_callback(
        task_id,
        TaskCallbackRequest(
            sequence_token="wrong", kind="result", override=True, actor="operator-1"
        ),
        ctx=op_ctx,
        pool=pool,
    )
    assert res["status"] == "COMPLETED"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_progress_callback_leaves_task_waiting(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_ROBOT_YAML)
    run_id = await _seed_run(pool, tenant_id)

    task_id, token = await _drive_to_waiting_callback(pool, ctx, run_id, tenant_id, compiled)

    res = await robot_callback(
        task_id,
        TaskCallbackRequest(sequence_token=token, kind="progress", output_json={"pct": 50}),
        ctx=ctx,
        pool=pool,
    )
    assert res["status"] == "WAITING_CALLBACK"
    async with rls_connection(pool, ctx) as conn:
        status = await conn.fetchval(
            "SELECT status FROM workflow.biz_task_instance WHERE task_id=$1", task_id
        )
    assert status == "WAITING_CALLBACK"
