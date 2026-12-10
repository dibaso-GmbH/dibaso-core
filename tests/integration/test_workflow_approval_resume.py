"""Integration tests for plan 170 A0 — gateway-aware materialization, the
loop ``iteration`` column (migration 0010), and the approval resume path.

Require Docker (``pg_env``) + Alembic.
"""

import json
import uuid

import pytest
import yaml
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.scheduler import materialize_next_tasks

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
                "node_type": "gateway",
                "node_key": "admission_gate",
                "gateway_type": "if",
                "condition_cel": "admission.verdict == 'ALLOW'",
            },
            {
                "node_type": "task",
                "node_key": "preview",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "gateway",
                "node_key": "preview_gate",
                "gateway_type": "if",
                "condition_cel": "preview.passed == true",
            },
            {
                "node_type": "task",
                "node_key": "approve",
                "task_kind": "human_form",
                "actor_kind": "HUMAN",
            },
            {
                "node_type": "task",
                "node_key": "quarantine",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "admission", "to_node": "admission_gate"},
            {
                "from_node": "admission_gate",
                "to_node": "preview",
                "condition_cel": "admission.verdict == 'ALLOW'",
            },
            {
                "from_node": "admission_gate",
                "to_node": "quarantine",
                "condition_cel": "admission.verdict != 'ALLOW'",
            },
            {"from_node": "preview", "to_node": "preview_gate"},
            {
                "from_node": "preview_gate",
                "to_node": "approve",
                "condition_cel": "preview.passed == true",
            },
            {
                "from_node": "preview_gate",
                "to_node": "quarantine",
                "condition_cel": "preview.passed != true",
            },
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


async def _seed_run(pool, tenant_id: uuid.UUID, *, input_json: dict | None = None):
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
            "VALUES ($1, $2, 'appr', '1', 1, true, $3, 'h', 'CORE', 't')",
            tenant_id,
            workflow_id,
            _APPROVAL_YAML,
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_run "
            "(tenant_id, run_id, workflow_id, slug, version, status, "
            " trigger_kind, input_json, created_by) "
            "VALUES ($1, $2, $3, 'appr', '1', 'RUNNING', 'MANUAL', $4, 't')",
            tenant_id,
            run_id,
            workflow_id,
            json.dumps(input_json) if input_json is not None else None,
        )
    return workflow_id, run_id


async def _complete(pool, ctx, run_id, node_key, output: dict):
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status='COMPLETED', "
            "output_json=$3 WHERE run_id=$1 AND node_key=$2",
            run_id,
            node_key,
            json.dumps(output),
        )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_iteration_column_and_unique_index_present(pg_env, migrated_pool):
    conn = await pg_env.connect()
    try:
        cols = {
            r["column_name"]
            for r in await conn.fetch(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema='workflow' AND table_name='biz_task_instance'"
            )
        }
        assert "iteration" in cols
        idxs = {
            r["indexname"]
            for r in await conn.fetch(
                "SELECT indexname FROM pg_indexes WHERE schemaname='workflow'"
            )
        }
        assert "uq_biz_task_instance_node_iteration" in idxs
    finally:
        await conn.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_allow_branch_progresses_to_human_approval(migrated_pool):
    pool = migrated_pool
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_APPROVAL_YAML)

    assert await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled) == ["admission"]

    await _complete(pool, ctx, run_id, "admission", {"verdict": "ALLOW"})
    assert await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled) == ["preview"]

    await _complete(pool, ctx, run_id, "preview", {"passed": True})
    assert await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled) == ["approve"]

    async with rls_connection(pool, ctx) as conn:
        rows = {
            r["node_key"]
            for r in await conn.fetch(
                "SELECT node_key FROM workflow.biz_task_instance WHERE run_id=$1", run_id
            )
        }
    assert "quarantine" not in rows
    assert {"admission", "preview", "approve"} <= rows

    async with rls_connection(pool, ctx) as conn:
        decisions = {
            r["node_key"]: json.loads(r["data_json"])
            if isinstance(r["data_json"], str)
            else r["data_json"]
            for r in await conn.fetch(
                "SELECT node_key, data_json FROM workflow.biz_run_event "
                "WHERE run_id=$1 AND event_type='GATEWAY_DECISION'",
                run_id,
            )
        }
    assert decisions["admission_gate"]["chosen"] == "preview"
    assert decisions["preview_gate"]["chosen"] == "approve"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_deny_branch_routes_to_quarantine(migrated_pool):
    pool = migrated_pool
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_APPROVAL_YAML)

    assert await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled) == ["admission"]
    await _complete(pool, ctx, run_id, "admission", {"verdict": "DENY"})
    assert await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled) == ["quarantine"]

    async with rls_connection(pool, ctx) as conn:
        rows = {
            r["node_key"]
            for r in await conn.fetch(
                "SELECT node_key FROM workflow.biz_task_instance WHERE run_id=$1", run_id
            )
        }
    assert "preview" not in rows
    assert "approve" not in rows


@pytest.mark.integration
@pytest.mark.asyncio
async def test_materialization_is_idempotent(migrated_pool):
    pool = migrated_pool
    tenant_id = uuid.uuid4()
    _, run_id = await _seed_run(pool, tenant_id)
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_APPROVAL_YAML)

    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    await _complete(pool, ctx, run_id, "admission", {"verdict": "ALLOW"})
    first = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    second = await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    assert first == ["preview"]
    assert second == []

    async with rls_connection(pool, ctx) as conn:
        count = await conn.fetchval(
            "SELECT count(*) FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='GATEWAY_DECISION' AND node_key='admission_gate'",
            run_id,
        )
    assert count == 1
