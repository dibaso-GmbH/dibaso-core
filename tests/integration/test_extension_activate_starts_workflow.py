"""D1 + E1 integration — activation routes through the extension-approval
workflow, the CORE definition is lazily registered, the deterministic gates run
to completion, and the run pauses at the human approval node.

Requires Docker (``pg_env``) + Alembic. The full approve → stage → promote →
ACTIVE path is covered by the F1 good-path e2e.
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
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_composition.api import ActivateRequest, activate
from dibaso_composition.workflow_steps import register_handlers
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.executors import get_executor
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    complete_task,
    materialize_next_tasks,
    start_task_attempt,
)

BUNDLE_ID = "customer-master-data-pack"
BUNDLE_VERSION = "1.0.0"


def _ctx(tenant_id: uuid.UUID) -> SecurityContext:
    return SecurityContext(
        subject="admin",
        tenant_id=tenant_id,
        principal_id=uuid.uuid4(),
        principal_type="USER",
        roles=frozenset({"platform_admin"}),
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


async def _drive_until_quiescent(pool, ctx, *, max_iters: int = 40) -> None:
    """Mirror the worker body: claim → execute → complete/wait → materialize,
    until no QUEUED task remains (i.e. the DAG paused or finished)."""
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
            executor = get_executor(_task_kind(task))
            result = await executor.execute(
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
    raise AssertionError("DAG did not quiesce within max_iters")


async def _seed_tenant(pool, ctx) -> None:
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) "
            "VALUES($1, $2, $3) ON CONFLICT DO NOTHING",
            ctx.tenant_id,
            uuid.uuid4(),
            "T",
        )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_activate_starts_and_links_approval_workflow(migrated_pool, monkeypatch):
    pool = migrated_pool
    ctx = _ctx(uuid.uuid4())
    await _seed_tenant(pool, ctx)
    monkeypatch.setattr(comp_api, "_pool", pool, raising=False)

    result = await activate(
        ActivateRequest(bundle_id=BUNDLE_ID, bundle_version=BUNDLE_VERSION), ctx
    )

    run_id = uuid.UUID(result["workflow"]["run_id"])
    activation_id = result["activation"]["activation_id"]
    assert result["activation"]["status"] == "IN_APPROVAL"
    assert result["workflow"]["requires_hitl"] is True

    async with rls_connection(pool, ctx) as conn:
        act = await conn.fetchrow(
            "SELECT status, workflow_run_id FROM platform.extension_activation "
            "WHERE activation_id=$1::uuid",
            activation_id,
        )
        run = await conn.fetchrow(
            "SELECT status, input_json FROM workflow.biz_workflow_run WHERE run_id=$1",
            run_id,
        )
    assert act["status"] == "IN_APPROVAL"
    assert act["workflow_run_id"] == run_id
    run_input = run["input_json"]
    if isinstance(run_input, str):
        run_input = json.loads(run_input)
    assert run_input["auto_approve"] is False
    assert run_input["require_distinct_approver"] is True
    assert run_input["admission_facts"]  # seeded, non-empty
    assert run_input["workflow_run_id"] == str(run_id)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_deterministic_gates_run_then_pause_at_human_approval(migrated_pool, monkeypatch):
    pool = migrated_pool
    ctx = _ctx(uuid.uuid4())
    await _seed_tenant(pool, ctx)
    monkeypatch.setattr(comp_api, "_pool", pool, raising=False)
    register_handlers()

    result = await activate(
        ActivateRequest(bundle_id=BUNDLE_ID, bundle_version=BUNDLE_VERSION), ctx
    )
    run_id = uuid.UUID(result["workflow"]["run_id"])
    activation_id = result["activation"]["activation_id"]

    await _drive_until_quiescent(pool, ctx)

    async with rls_connection(pool, ctx) as conn:
        tasks = {
            r["node_key"]: r["status"]
            for r in await conn.fetch(
                "SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id=$1",
                run_id,
            )
        }
        gates = [
            r["gate"]
            for r in await conn.fetch(
                "SELECT gate FROM platform.extension_approval_event "
                "WHERE activation_id=$1::uuid ORDER BY created_at",
                activation_id,
            )
        ]

    # Deterministic gates completed; run is paused waiting for a human.
    assert tasks.get("static_admission") == "COMPLETED"
    assert tasks.get("hermetic_preview") == "COMPLETED"
    assert tasks.get("verify_artifact") == "COMPLETED"
    assert tasks.get("human_approval") == "WAITING_APPROVAL"
    # No promotion happened yet.
    assert "stage" not in tasks
    assert "promote" not in tasks
    # The approval ledger recorded each deterministic gate.
    assert "static_admission" in gates
    assert "hermetic_preview" in gates
    assert "verify_artifact" in gates
