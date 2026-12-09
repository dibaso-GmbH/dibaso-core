"""Integration test for plan 170 I2 — loop gateway state accumulation.

A single-node loop body (``robot_pick``) is re-materialized once per iteration;
each iteration's output is accumulated into a list addressable in CEL as
``robot_pick.accumulated``. The loop condition sums the accumulated quantities
(``sum(...map(o, o.picked_qty))``) and breaks out when the target is reached.

Requires Docker (``pg_env``) + Alembic.
"""

import json
import uuid

import pytest
import yaml
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.scheduler import materialize_next_tasks

_LOOP_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "entry",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "robot_pick",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "gateway",
                "node_key": "loop_gw",
                "gateway_type": "loop",
                "loop_condition_cel": "sum(robot_pick.accumulated.map(o, o.picked_qty)) < inputs.required_qty",
            },
            {
                "node_type": "task",
                "node_key": "done",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "entry", "to_node": "robot_pick"},
            {"from_node": "robot_pick", "to_node": "loop_gw"},
            {"from_node": "loop_gw", "to_node": "robot_pick"},
            {"from_node": "loop_gw", "to_node": "done"},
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


async def _seed_run(pool, tenant_id: uuid.UUID, *, input_json: dict) -> uuid.UUID:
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
            "VALUES ($1, $2, 'loop', '1', 1, true, $3, 'h', 'CORE', 't')",
            tenant_id,
            workflow_id,
            _LOOP_YAML,
        )
        await conn.execute(
            "INSERT INTO workflow.biz_workflow_run "
            "(tenant_id, run_id, workflow_id, slug, version, status, "
            " trigger_kind, input_json, created_by) "
            "VALUES ($1, $2, $3, 'loop', '1', 'RUNNING', 'MANUAL', $4, 't')",
            tenant_id,
            run_id,
            workflow_id,
            json.dumps(input_json),
        )
    return run_id


async def _complete_latest_queued(pool, ctx, run_id, node_key, output: dict) -> int:
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            "SELECT task_id, iteration FROM workflow.biz_task_instance "
            "WHERE run_id=$1 AND node_key=$2 AND status='QUEUED' "
            "ORDER BY iteration DESC LIMIT 1",
            run_id,
            node_key,
        )
        assert row is not None, f"no QUEUED {node_key} to complete"
        await conn.execute(
            "UPDATE workflow.biz_task_instance SET status='COMPLETED', "
            "output_json=$2 WHERE task_id=$1",
            row["task_id"],
            json.dumps(output),
        )
    return row["iteration"]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_loop_accumulates_until_cel_sum_breaks_out(migrated_pool):
    pool = migrated_pool
    tenant_id = uuid.uuid4()
    ctx = _ctx(tenant_id)
    compiled = compile_workflow(_LOOP_YAML)

    run_id = await _seed_run(pool, tenant_id, input_json={"required_qty": 10})

    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    await _complete_latest_queued(pool, ctx, run_id, "entry", {"ready": True})
    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)

    picks_completed = 0
    for _ in range(20):
        async with rls_connection(pool, ctx) as conn:
            pending = await conn.fetchrow(
                "SELECT task_id FROM workflow.biz_task_instance "
                "WHERE run_id=$1 AND node_key='robot_pick' AND status='QUEUED'",
                run_id,
            )
            done_row = await conn.fetchrow(
                "SELECT status FROM workflow.biz_task_instance WHERE run_id=$1 AND node_key='done'",
                run_id,
            )
        if done_row is not None:
            break
        assert pending is not None, "loop stalled before exit"
        await _complete_latest_queued(pool, ctx, run_id, "robot_pick", {"picked_qty": 2})
        picks_completed += 1
        await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)

    assert picks_completed == 5

    async with rls_connection(pool, ctx) as conn:
        pick_rows = await conn.fetch(
            "SELECT iteration, status, output_json FROM workflow.biz_task_instance "
            "WHERE run_id=$1 AND node_key='robot_pick' ORDER BY iteration",
            run_id,
        )
        continues = await conn.fetchval(
            "SELECT count(*) FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='LOOP_CONTINUE'",
            run_id,
        )
        exits = await conn.fetchval(
            "SELECT count(*) FROM workflow.biz_run_event "
            "WHERE run_id=$1 AND event_type='LOOP_EXIT'",
            run_id,
        )
        done_status = await conn.fetchval(
            "SELECT status FROM workflow.biz_task_instance WHERE run_id=$1 AND node_key='done'",
            run_id,
        )

    assert [r["iteration"] for r in pick_rows] == [0, 1, 2, 3, 4]
    assert all(r["status"] == "COMPLETED" for r in pick_rows)

    total = 0
    for r in pick_rows:
        out = r["output_json"]
        out = json.loads(out) if isinstance(out, str) else out
        total += out["picked_qty"]
    assert total == 10

    assert continues == 4
    assert exits == 1
    assert done_status == "QUEUED"
