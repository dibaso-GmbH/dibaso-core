"""F1 red-team — a destructive extension can NEVER reach human approval.

A schema-valid extension whose migration drops a framework-owned table
(``platform.tenant``) must be denied by static admission and routed straight to
quarantine. No ``human_approval`` task may be created (a human must never get
the chance to wave it through), and the destructive DDL must never run.

Requires Docker + Alembic.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest

alembic = pytest.importorskip("alembic")
asyncpg = pytest.importorskip("asyncpg")

from alembic import command
from alembic.config import Config
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_composition.activator import build_plan
from dibaso_composition.workflow_definitions import seed_core_workflow_definitions
from dibaso_composition.workflow_steps import register_handlers
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.executors import get_executor
from dibaso_workflows.launcher import start_workflow_run
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    complete_task,
    materialize_next_tasks,
    start_task_attempt,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURES = str(REPO_ROOT / "tests" / "fixtures" / "extensions")
BAD_BUNDLE = "bad-destructive-bundle"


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
    cfg = Config(str(REPO_ROOT / "apps" / "core_api" / "alembic.ini"))
    cfg.set_main_option("script_location", str(REPO_ROOT / "apps" / "core_api" / "alembic"))
    monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", pg_env.dsn)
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


async def _drive(pool, ctx, *, max_iters: int = 40) -> None:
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


@pytest.mark.integration
@pytest.mark.asyncio
async def test_destructive_extension_denied_before_human_approval(migrated_pool):
    pool = migrated_pool
    ctx = _ctx(uuid.uuid4())

    # Real admission facts from the destructive fixture — admission must DENY.
    plan = build_plan(BAD_BUNDLE, "1.0.0", examples_dir=FIXTURES)
    assert (plan.admission or {}).get("verdict") == "DENY"

    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) "
            "VALUES($1,$2,$3) ON CONFLICT DO NOTHING",
            ctx.tenant_id,
            uuid.uuid4(),
            "T",
        )
        activation_id = uuid.uuid4()
        await conn.execute(
            "INSERT INTO platform.extension_activation "
            "(activation_id, tenant_id, bundle_id, bundle_version, status, plan_id) "
            "VALUES ($1,$2,$3,'1.0.0','IN_APPROVAL',$4)",
            activation_id,
            ctx.tenant_id,
            BAD_BUNDLE,
            uuid.uuid4(),
        )

    await seed_core_workflow_definitions(pool, ctx)
    register_handlers()

    run_input = {
        "activation_id": str(activation_id),
        "bundle_id": BAD_BUNDLE,
        "bundle_version": "1.0.0",
        "plan_id": plan.plan_id,
        "capsule_digest": plan.snapshot.hash,
        "tenant_id": str(ctx.tenant_id),
        "requested_by": str(ctx.principal_id),
        "require_distinct_approver": True,
        "auto_approve": False,
        "admission_facts": plan.admission_facts or {},
        "capsule": {"extension_id": BAD_BUNDLE, "version": "1.0.0", "digest": plan.snapshot.hash},
        "production": False,
        "preview": {"passed": True, "evidence_ref": "x"},
        "quarantine_state": "DENIED",
    }
    started = await start_workflow_run(
        pool,
        ctx,
        slug="extension-approval",
        input_json=run_input,
        idempotency_key=str(activation_id),
        created_by=str(ctx.principal_id),
        platform=True,
    )
    run_id = started.run_id

    await _drive(pool, ctx)

    async with rls_connection(pool, ctx) as conn:
        states = {
            r["node_key"]: r["status"]
            for r in await conn.fetch(
                "SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id=$1",
                run_id,
            )
        }
        admission = await conn.fetchrow(
            "SELECT decision, reason FROM platform.extension_approval_event "
            "WHERE activation_id=$1::uuid AND gate='static_admission'",
            activation_id,
        )
        act_status = await conn.fetchval(
            "SELECT status FROM platform.extension_activation WHERE activation_id=$1::uuid",
            activation_id,
        )
        tenant_exists = await conn.fetchval("SELECT to_regclass('platform.tenant') IS NOT NULL")

    # Admission denied; the human approval node was NEVER created.
    assert states.get("static_admission") == "COMPLETED"
    assert "human_approval" not in states
    assert states.get("quarantine") == "COMPLETED"
    assert admission["decision"] == "DENY"
    assert "EXT_MIGRATION_FORBIDDEN_REF" in (admission["reason"] or "")
    assert act_status == "DENIED"
    # The destructive DROP never executed.
    assert tenant_exists is True


_FORGED_PROMOTE_YAML = """
metadata:
  slug: forged-promote
  version: 0.1.0
nodes:
  - node_type: task
    node_key: promote
    task_kind: system_step
    actor_kind: SYSTEM
    input_mapping:
      purpose: extension.promote
edges: []
"""


@pytest.mark.integration
@pytest.mark.asyncio
async def test_extension_approval_is_not_startable_through_the_generic_launcher(migrated_pool):
    ctx = _ctx(uuid.uuid4())
    await seed_core_workflow_definitions(migrated_pool, ctx)
    with pytest.raises(AppError) as exc:
        await start_workflow_run(
            migrated_pool, ctx, slug="extension-approval", input_json={"auto_approve": True}
        )
    assert exc.value.code == "WF_DEFINITION_NOT_FOUND"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_tenant_definition_cannot_run_extension_steps(migrated_pool):
    pool = migrated_pool
    ctx = _ctx(uuid.uuid4())
    register_handlers()
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_definition (tenant_id, slug, version, "
            "version_ordinal, definition_yaml, definition_hash, source_kind, created_by) "
            "VALUES ($1, 'forged-promote', '0.1.0', 1, $2, 'h', 'CORE', 'attacker')",
            ctx.tenant_id,
            _FORGED_PROMOTE_YAML,
        )
    await start_workflow_run(
        pool, ctx, slug="forged-promote", input_json={"activation_id": str(uuid.uuid4())}
    )
    [task] = await claim_ready_tasks(pool, ctx, limit=10)
    with pytest.raises(AppError) as exc:
        await get_executor("system_step").execute(task=task, run={}, context={}, pool=pool, ctx=ctx)
    assert exc.value.code == "WF_SYSTEM_STEP_PLATFORM_ONLY"
