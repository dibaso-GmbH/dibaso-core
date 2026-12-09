"""A2 integration tests — reject path, REJECTED run outcome, and
segregation-of-duties (self-approval forbidden). Require Docker + Alembic.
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
from core_api.workflow_api import approve_task, reject_task
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.contracts.api import TaskApproveRequest, TaskRejectRequest
from dibaso_workflows.contracts.engine import build_task_input_envelope

_APPROVAL_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "admission",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "approve",
                "task_kind": "human_form",
                "actor_kind": "HUMAN",
            },
            {
                "node_type": "gateway",
                "node_key": "decision_gate",
                "gateway_type": "if",
                "condition_cel": "approve.decision == 'approved'",
            },
            {
                "node_type": "task",
                "node_key": "promote",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "quarantine",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "admission", "to_node": "approve"},
            {"from_node": "approve", "to_node": "decision_gate"},
            {
                "from_node": "decision_gate",
                "to_node": "promote",
                "condition_cel": "approve.decision == 'approved'",
            },
            {
                "from_node": "decision_gate",
                "to_node": "quarantine",
                "condition_cel": "approve.decision != 'approved'",
            },
        ],
    }
)


def _ctx(tenant_id: uuid.UUID, subject: str = "author") -> SecurityContext:
    return SecurityContext(
        subject=subject,
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="USER",
        roles=frozenset({"workflow_approver"}),
        claims={},
    )


@pytest.fixture
async def migrated_pg(pg_env, monkeypatch):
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


async def _seed_run_with_waiting_approval(
    pool, tenant_id, *, require_distinct=False, author="author"
):
    ctx = _ctx(tenant_id, subject=author)
    workflow_id = uuid.uuid4()
    run_id = uuid.uuid4()
    run_input = {"require_distinct_approver": require_distinct, "requested_by": author}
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
            "(tenant_id, workflow_id, slug, version, version_ordinal, enabled, "
            " definition_yaml, definition_hash, source_kind, created_by) "
            "VALUES ($1, $2, 'appr', '1', 1, true, $3, 'h', 'CORE', $4)",
            tenant_id,
            workflow_id,
            _APPROVAL_YAML,
            author,
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_run "
            "(tenant_id, run_id, workflow_id, slug, version, status, "
            " trigger_kind, input_json, created_by) "
            "VALUES ($1, $2, $3, 'appr', '1', 'WAITING_APPROVAL', 'MANUAL', $4, $5)",
            tenant_id,
            run_id,
            workflow_id,
            json.dumps(run_input),
            author,
        )
        # admission already COMPLETED; approve is WAITING_APPROVAL.
        await conn.execute(
            "INSERT INTO workflow.biz_task_instance "
            "(tenant_id, run_id, node_key, iteration, status, actor_kind, "
            " output_json, created_by) "
            "VALUES ($1, $2, 'admission', 0, 'COMPLETED', 'SYSTEM', $3, 't')",
            tenant_id,
            run_id,
            json.dumps({"ok": True}),
        )
        task_id = await conn.fetchval(
            "INSERT INTO workflow.biz_task_instance "
            "(tenant_id, run_id, node_key, iteration, status, actor_kind, "
            " input_json, created_by) "
            "VALUES ($1, $2, 'approve', 0, 'WAITING_APPROVAL', 'HUMAN', $3, 't') "
            "RETURNING task_id",
            tenant_id,
            run_id,
            json.dumps(
                build_task_input_envelope(task_kind="human_form", mapping={"mode": "approval"})
            ),
        )
    return run_id, task_id


@pytest.mark.integration
@pytest.mark.asyncio
async def test_reject_transitions_to_rejected_and_routes_quarantine(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    run_id, task_id = await _seed_run_with_waiting_approval(pool, tenant_id)
    ctx = _ctx(tenant_id, subject="reviewer")

    out = await reject_task(task_id, TaskRejectRequest(reason="bad sbom"), ctx=ctx, pool=pool)
    assert out["status"] == "REJECTED"

    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            "SELECT status, output_json FROM workflow.biz_task_instance WHERE task_id=$1",
            task_id,
        )
        decision = (
            json.loads(row["output_json"])
            if isinstance(row["output_json"], str)
            else row["output_json"]
        )
        assert row["status"] == "REJECTED"
        assert decision["decision"] == "rejected"
        assert decision["decided_by"] == "reviewer"

        # TASK_REJECTED event recorded.
        ev = await conn.fetchval(
            "SELECT count(*) FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='TASK_REJECTED'",
            run_id,
        )
        assert ev == 1

        # Rejection routed to the quarantine branch (not promote).
        nodes = {
            r["node_key"]
            for r in await conn.fetch(
                "SELECT node_key FROM workflow.biz_task_instance WHERE run_id=$1", run_id
            )
        }
        assert "quarantine" in nodes
        assert "promote" not in nodes


@pytest.mark.integration
@pytest.mark.asyncio
async def test_rejected_run_is_unsuccessful_after_quarantine(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    run_id, task_id = await _seed_run_with_waiting_approval(pool, tenant_id)
    ctx = _ctx(tenant_id, subject="reviewer")

    await reject_task(task_id, TaskRejectRequest(reason="x"), ctx=ctx, pool=pool)
    # Complete the quarantine compensation task, then resume to finalize.
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status='COMPLETED', output_json=$2 "
            "WHERE run_id=$1 AND node_key='quarantine'",
            run_id,
            json.dumps({"quarantined": True}),
        )
    from dibaso_workflows.control import resume_run

    await resume_run(pool, ctx, run_id, tenant_id)

    async with rls_connection(pool, ctx) as conn:
        status = await conn.fetchval(
            "SELECT status FROM workflow.biz_workflow_run WHERE run_id=$1", run_id
        )
    assert status == "FAILED"  # rejection => unsuccessful outcome


@pytest.mark.integration
@pytest.mark.asyncio
async def test_self_approval_forbidden_when_distinct_required(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    run_id, task_id = await _seed_run_with_waiting_approval(
        pool, tenant_id, require_distinct=True, author="alice"
    )
    # Author tries to approve their own request.
    author_ctx = _ctx(tenant_id, subject="alice")
    with pytest.raises(AppError, match="WF_APPROVAL_SELF_APPROVAL_FORBIDDEN"):
        await approve_task(task_id, TaskApproveRequest(), ctx=author_ctx, pool=pool)

    # A distinct approver succeeds.
    other_ctx = _ctx(tenant_id, subject="bob")
    out = await approve_task(task_id, TaskApproveRequest(reason="ok"), ctx=other_ctx, pool=pool)
    assert out["status"] == "APPROVED"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_self_approval_allowed_when_distinct_not_required(migrated_pg):
    _, pool = migrated_pg
    tenant_id = uuid.uuid4()
    run_id, task_id = await _seed_run_with_waiting_approval(
        pool, tenant_id, require_distinct=False, author="alice"
    )
    author_ctx = _ctx(tenant_id, subject="alice")
    out = await approve_task(task_id, TaskApproveRequest(), ctx=author_ctx, pool=pool)
    assert out["status"] == "APPROVED"
