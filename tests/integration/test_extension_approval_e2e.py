"""F1 mandatory e2e — extension approval good path and reject path.

Drives a real activation through the full extension-approval workflow against
Postgres: deterministic gates → human approval → stage → promote → ACTIVE
(good path), and gates → reject → quarantine → DENIED (reject path).

The worker body is driven in-process (claim → execute → complete → materialize)
so the test owns the loop deterministically. Requires Docker + Alembic.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest

alembic = pytest.importorskip("alembic")
asyncpg = pytest.importorskip("asyncpg")

import dibaso_composition.api as comp_api
from alembic import command
from alembic.config import Config
from core_api.workflow_api import approve_task, reject_task
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_composition.api import ActivateRequest, activate
from dibaso_composition.workflow_steps import register_handlers
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.api import TaskApproveRequest, TaskRejectRequest
from dibaso_workflows.executors import get_executor
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    complete_task,
    materialize_next_tasks,
    start_task_attempt,
)

BUNDLE_ID = "customer-master-data-pack"
BUNDLE_VERSION = "1.0.0"


def _ctx(tenant_id: uuid.UUID, principal_id: uuid.UUID) -> SecurityContext:
    return SecurityContext(
        subject="admin",
        tenant_id=tenant_id,
        principal_id=principal_id,
        principal_type="USER",
        roles=frozenset({"platform_admin", "extension.approver"}),
        claims={},
    )


@pytest.fixture
async def migrated_pool(pg_env, monkeypatch):
    repo_root = Path(__file__).resolve().parents[2]
    cfg = Config(str(repo_root / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(repo_root / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
    monkeypatch.setenv("DIBASO_EXTENSION_DEV_MODE", "1")
    command.upgrade(cfg, "head")
    pool = await asyncpg.create_pool(pg_env.dsn, min_size=1, max_size=4)
    try:
        yield pool
    finally:
        await pool.close()


def _task_kind(task: dict) -> str:
    ij = task.get("input_json") or {}
    if isinstance(ij, str):
        ij = json.loads(ij)
    return ij.get("task_kind", "system_step")


async def _drive(pool, ctx, *, max_iters: int = 60) -> None:
    for _ in range(max_iters):
        tasks = await claim_ready_tasks(pool, ctx, limit=10)
        if not tasks:
            return
        for task in tasks:
            await start_task_attempt(
                pool,
                ctx,
                task_id=task["task_id"],
                tenant_id=task["tenant_id"],
                executor_id="test",
            )
            result = await get_executor(_task_kind(task)).execute(
                task=task,
                run={},
                context={},
                pool=pool,
                ctx=ctx,
            )
            if result.waiting_status:
                async with rls_connection(pool, ctx) as conn:
                    await conn.execute(
                        "UPDATE workflow.biz_task_instance SET status=$2 WHERE task_id=$1",
                        task["task_id"],
                        result.waiting_status,
                    )
            else:
                await complete_task(pool, ctx, task["task_id"], result.output_json)
                async with rls_connection(pool, ctx) as conn:
                    row = await conn.fetchrow(
                        "SELECT d.definition_yaml FROM workflow.biz_workflow_run r "
                        "JOIN workflow.biz_workflow_definition d ON d.workflow_id=r.workflow_id "
                        "WHERE r.run_id=$1",
                        task["run_id"],
                    )
                compiled = compile_workflow(row["definition_yaml"])
                await materialize_next_tasks(
                    pool,
                    ctx,
                    task["run_id"],
                    task["tenant_id"],
                    compiled,
                )
    raise AssertionError("DAG did not quiesce")


async def _seed_tenant(pool, ctx) -> None:
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) "
            "VALUES($1, $2, $3) ON CONFLICT DO NOTHING",
            ctx.tenant_id,
            uuid.uuid4(),
            "T",
        )


async def _human_task(pool, ctx, run_id):
    async with rls_connection(pool, ctx) as conn:
        return await conn.fetchval(
            "SELECT task_id FROM workflow.biz_task_instance "
            "WHERE run_id=$1 AND node_key='human_approval'",
            run_id,
        )


async def _states(pool, ctx, run_id):
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(
            "SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id=$1",
            run_id,
        )
    return {r["node_key"]: r["status"] for r in rows}


@pytest.mark.integration
@pytest.mark.asyncio
async def test_good_path_approve_promotes_to_active(migrated_pool, monkeypatch):
    pool = migrated_pool
    requester = uuid.uuid4()
    ctx = _ctx(uuid.uuid4(), requester)
    await _seed_tenant(pool, ctx)
    monkeypatch.setattr(comp_api, "_pool", pool, raising=False)
    register_handlers()

    result = await activate(
        ActivateRequest(bundle_id=BUNDLE_ID, bundle_version=BUNDLE_VERSION), ctx
    )
    run_id = uuid.UUID(result["workflow"]["run_id"])
    activation_id = result["activation"]["activation_id"]

    await _drive(pool, ctx)
    states = await _states(pool, ctx, run_id)
    assert states["human_approval"] == "WAITING_APPROVAL"

    # A DISTINCT approver approves (separation of duties).
    approver = _ctx(ctx.tenant_id, uuid.uuid4())
    task_id = await _human_task(pool, ctx, run_id)
    res = await approve_task(task_id, TaskApproveRequest(reason="ok"), approver, pool)
    assert res["status"] == "APPROVED"

    # Drive the staged + promote system steps to completion.
    await _drive(pool, ctx)
    states = await _states(pool, ctx, run_id)
    assert states["stage"] == "COMPLETED"
    assert states["promote"] == "COMPLETED"
    assert "quarantine" not in states

    async with rls_connection(pool, ctx) as conn:
        act = await conn.fetchrow(
            "SELECT status FROM platform.extension_activation WHERE activation_id=$1::uuid",
            activation_id,
        )
        snap = await conn.fetchval(
            "SELECT count(*) FROM platform.extension_snapshot s "
            "JOIN platform.extension_activation a ON a.snapshot_id = s.snapshot_id "
            "WHERE a.activation_id=$1::uuid",
            activation_id,
        )
        applied = await conn.fetchval(
            "SELECT count(*) FROM platform.extension_migration_state WHERE status = 'APPLIED'"
        )
    assert act["status"] == "ACTIVE"
    assert snap == 1
    assert applied == 3


@pytest.mark.integration
@pytest.mark.asyncio
async def test_reject_path_quarantines(migrated_pool, monkeypatch):
    pool = migrated_pool
    ctx = _ctx(uuid.uuid4(), uuid.uuid4())
    await _seed_tenant(pool, ctx)
    monkeypatch.setattr(comp_api, "_pool", pool, raising=False)
    register_handlers()

    result = await activate(
        ActivateRequest(bundle_id=BUNDLE_ID, bundle_version=BUNDLE_VERSION), ctx
    )
    run_id = uuid.UUID(result["workflow"]["run_id"])
    activation_id = result["activation"]["activation_id"]

    await _drive(pool, ctx)
    task_id = await _human_task(pool, ctx, run_id)

    approver = _ctx(ctx.tenant_id, uuid.uuid4())
    res = await reject_task(task_id, TaskRejectRequest(reason="no"), approver, pool)
    assert res["status"] == "REJECTED"

    await _drive(pool, ctx)
    states = await _states(pool, ctx, run_id)
    assert states["human_approval"] == "REJECTED"
    assert states["quarantine"] == "COMPLETED"
    assert "stage" not in states
    assert "promote" not in states

    async with rls_connection(pool, ctx) as conn:
        act = await conn.fetchval(
            "SELECT status FROM platform.extension_activation WHERE activation_id=$1::uuid",
            activation_id,
        )
    assert act == "DENIED"
