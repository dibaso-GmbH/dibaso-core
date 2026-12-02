"""Integration tests for the MCP workflow tools against real Postgres.

Proves the MCP surface now enforces the SAME invariants as the core_api REST
routes (both call ``dibaso_workflows.control``), and that the MCP task-approval
gate (docs/architecture/mcp_task_approval_gate.md) holds end-to-end:

- flag OFF (default): ``approve_task`` changes nothing in the database;
- flag ON: self-approval is still forbidden when the run requires a distinct
  approver; a distinct human approval records the decision (with
  ``channel='mcp'``), appends ``TASK_APPROVED`` and resumes the run;
- ``start_workflow`` honours idempotency and emits ``RUN_STARTED`` once;
- ``rewind_run`` bumps the revision and appends ``RUN_REWOUND``.

Requires Docker + Alembic.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest

alembic = pytest.importorskip("alembic")
asyncpg = pytest.importorskip("asyncpg")

import mcp_server.main as mcp_main
import yaml
from alembic import command
from alembic.config import Config
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.contracts.engine import build_task_input_envelope

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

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


class _McpCtx:
    request_context = None


def _ctx(tenant_id: uuid.UUID, subject: str, principal_type: str = "HUMAN") -> SecurityContext:
    return SecurityContext(
        subject=subject,
        tenant_id=tenant_id,
        principal_id=None,
        principal_type=principal_type,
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
        yield pool
    finally:
        await pool.close()


@pytest.fixture
def mcp_as(monkeypatch, migrated_pg):
    """Point the MCP module at the test pool and act as a given principal."""
    monkeypatch.setattr(mcp_main, "_pool", migrated_pg)

    def _act(sec: SecurityContext) -> None:
        async def _fixed(*_a, **_k):
            return sec

        monkeypatch.setattr(mcp_main, "_ctx_security", _fixed)

    return _act


async def _seed(pool, tenant_id, *, author="alice", require_distinct=True):
    ctx = _ctx(tenant_id, author)
    workflow_id, run_id = uuid.uuid4(), uuid.uuid4()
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


async def _task_status(pool, ctx, task_id):
    async with rls_connection(pool, ctx) as conn:
        return await conn.fetchval(
            "SELECT status FROM workflow.biz_task_instance WHERE task_id=$1", task_id
        )


async def test_approve_disabled_by_default_changes_nothing(migrated_pg, mcp_as, monkeypatch):
    monkeypatch.delenv(mcp_main.MCP_TASK_APPROVAL_SETTING, raising=False)
    tenant_id = uuid.uuid4()
    _, task_id = await _seed(migrated_pg, tenant_id)
    bob = _ctx(tenant_id, "bob")
    mcp_as(bob)

    out = await mcp_main.approve_task(_McpCtx(), task_id=str(task_id))

    assert out["error_code"] == "MCP_TASK_APPROVAL_DISABLED"
    assert await _task_status(migrated_pg, bob, task_id) == "WAITING_APPROVAL"


async def test_self_approval_forbidden_over_mcp(migrated_pg, mcp_as, monkeypatch):
    monkeypatch.setenv(mcp_main.MCP_TASK_APPROVAL_SETTING, "1")
    tenant_id = uuid.uuid4()
    _, task_id = await _seed(migrated_pg, tenant_id, author="alice", require_distinct=True)
    alice = _ctx(tenant_id, "alice")
    mcp_as(alice)

    out = await mcp_main.approve_task(_McpCtx(), task_id=str(task_id))

    assert out["error_code"] == "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN"
    assert await _task_status(migrated_pg, alice, task_id) == "WAITING_APPROVAL"


async def test_agent_principal_cannot_approve_over_mcp(migrated_pg, mcp_as, monkeypatch):
    monkeypatch.setenv(mcp_main.MCP_TASK_APPROVAL_SETTING, "1")
    tenant_id = uuid.uuid4()
    _, task_id = await _seed(migrated_pg, tenant_id)
    bot = _ctx(tenant_id, "bot", principal_type="AGENT")
    mcp_as(bot)

    out = await mcp_main.approve_task(_McpCtx(), task_id=str(task_id))

    assert out["error_code"] == "MCP_TASK_APPROVAL_PRINCIPAL_FORBIDDEN"
    assert await _task_status(migrated_pg, bot, task_id) == "WAITING_APPROVAL"


async def test_distinct_human_approval_records_decision_and_resumes(
    migrated_pg, mcp_as, monkeypatch
):
    monkeypatch.setenv(mcp_main.MCP_TASK_APPROVAL_SETTING, "1")
    tenant_id = uuid.uuid4()
    run_id, task_id = await _seed(migrated_pg, tenant_id, author="alice")
    bob = _ctx(tenant_id, "bob")
    mcp_as(bob)

    out = await mcp_main.approve_task(
        _McpCtx(), task_id=str(task_id), reason="looks good", evidence_ref="ev-1"
    )
    assert out == {"task_id": str(task_id), "status": "APPROVED"}

    async with rls_connection(migrated_pg, bob) as conn:
        row = await conn.fetchrow(
            "SELECT status, output_json FROM workflow.biz_task_instance WHERE task_id=$1",
            task_id,
        )
        decision = row["output_json"]
        decision = json.loads(decision) if isinstance(decision, str) else decision
        assert row["status"] == "APPROVED"
        assert decision["decision"] == "approved"
        assert decision["decided_by"] == "bob"
        assert decision["channel"] == "mcp"

        ev = await conn.fetchrow(
            "SELECT data_json FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='TASK_APPROVED'",
            run_id,
        )
        data = ev["data_json"]
        data = json.loads(data) if isinstance(data, str) else data
        assert data["channel"] == "mcp"
        assert data["reason"] == "looks good"

        # Run resumed immediately: the gateway routed to promote, not quarantine.
        nodes = {
            r["node_key"]
            for r in await conn.fetch(
                "SELECT node_key FROM workflow.biz_task_instance WHERE run_id=$1", run_id
            )
        }
    assert "promote" in nodes
    assert "quarantine" not in nodes


async def test_start_workflow_is_idempotent_and_emits_run_started_once(migrated_pg, mcp_as):
    tenant_id = uuid.uuid4()
    await _seed(migrated_pg, tenant_id)  # creates the 'appr' definition
    alice = _ctx(tenant_id, "alice")
    mcp_as(alice)

    first = await mcp_main.start_workflow(_McpCtx(), slug="appr", idempotency_key="k-1")
    second = await mcp_main.start_workflow(_McpCtx(), slug="appr", idempotency_key="k-1")

    assert "error_code" not in first, first
    assert first["run_id"] == second["run_id"]
    assert first["reused"] is False
    assert second["reused"] is True

    async with rls_connection(migrated_pg, alice) as conn:
        started = await conn.fetchval(
            "SELECT count(*) FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='RUN_STARTED'",
            uuid.UUID(first["run_id"]),
        )
    assert started == 1


async def test_start_workflow_unknown_slug(migrated_pg, mcp_as):
    tenant_id = uuid.uuid4()
    await _seed(migrated_pg, tenant_id)
    mcp_as(_ctx(tenant_id, "alice"))

    out = await mcp_main.start_workflow(_McpCtx(), slug="does-not-exist")
    assert out["error_code"] == "MCP_DEFINITION_NOT_FOUND"


async def test_rewind_and_status(migrated_pg, mcp_as):
    tenant_id = uuid.uuid4()
    run_id, _ = await _seed(migrated_pg, tenant_id)
    alice = _ctx(tenant_id, "alice")
    mcp_as(alice)

    out = await mcp_main.rewind_run(_McpCtx(), run_id=str(run_id), from_node_key="admission")
    assert out["run_revision"] >= 1

    status = await mcp_main.get_workflow_status(_McpCtx(), run_id=str(run_id))
    assert status["run"]["run_revision"] == out["run_revision"]
    assert any(e["event_type"] == "RUN_REWOUND" for e in status["recent_events"])

    missing = await mcp_main.get_workflow_status(_McpCtx(), run_id=str(uuid.uuid4()))
    assert missing["error_code"] == "MCP_RUN_NOT_FOUND"

    # Regression: rewinding an already-materialized node used to collide with
    # uq_biz_task_instance_node_iteration. The requeue is a new iteration.
    async with rls_connection(migrated_pg, alice) as conn:
        rows = await conn.fetch(
            "SELECT iteration, status FROM workflow.biz_task_instance "
            "WHERE run_id=$1 AND node_key='admission' ORDER BY iteration",
            run_id,
        )
    # Existing rewind semantics: the prior instance (even COMPLETED) is marked
    # CANCELED; the requeue is the next iteration.
    assert [(r["iteration"], r["status"]) for r in rows] == [(0, "CANCELED"), (1, "QUEUED")]

    # A second rewind of the same node keeps working.
    again = await mcp_main.rewind_run(_McpCtx(), run_id=str(run_id), from_node_key="admission")
    assert again["run_revision"] == out["run_revision"] + 1


async def test_rest_rewind_uses_same_fixed_path(migrated_pg):
    """core_api's REST route delegates to the same control function."""
    from core_api.workflow_api import rewind_run as rest_rewind_run
    from dibaso_workflows.contracts.api import RunRewindRequest

    tenant_id = uuid.uuid4()
    run_id, _ = await _seed(migrated_pg, tenant_id)
    alice = _ctx(tenant_id, "alice")

    out = await rest_rewind_run(
        run_id, RunRewindRequest(from_node_key="approve"), ctx=alice, pool=migrated_pg
    )
    assert out["from_node_key"] == "approve"
    async with rls_connection(migrated_pg, alice) as conn:
        statuses = [
            r["status"]
            for r in await conn.fetch(
                "SELECT status FROM workflow.biz_task_instance "
                "WHERE run_id=$1 AND node_key='approve' ORDER BY iteration",
                run_id,
            )
        ]
    assert statuses == ["CANCELED", "QUEUED"]


async def test_list_pending_approvals_reports_gate_state(migrated_pg, mcp_as, monkeypatch):
    tenant_id = uuid.uuid4()
    _, task_id = await _seed(migrated_pg, tenant_id)
    mcp_as(_ctx(tenant_id, "bob"))

    monkeypatch.delenv(mcp_main.MCP_TASK_APPROVAL_SETTING, raising=False)
    out = await mcp_main.list_pending_approvals(_McpCtx())
    assert out["approval_via_mcp_enabled"] is False
    assert str(task_id) in {str(r["task_id"]) for r in out["pending_approvals"]}

    monkeypatch.setenv(mcp_main.MCP_TASK_APPROVAL_SETTING, "1")
    out = await mcp_main.list_pending_approvals(_McpCtx())
    assert out["approval_via_mcp_enabled"] is True
