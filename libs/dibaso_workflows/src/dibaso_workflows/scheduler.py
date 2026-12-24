"""Scheduler primitives: claim, attempt, complete/fail, sweeps, run events and DAG materialisation.

The DB-aware boundary between the deterministic runtime and persisted state: the only place that
reads the clock and jitter, persists what it chose, and hands it to the runtime as arguments.
"""

import json
import uuid
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.clock import Clock, JitterSource, RandomJitter, SystemClock
from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.contracts.dsl import GatewayNode, RetryPolicy, TaskNode
from dibaso_workflows.contracts.engine import (
    build_task_input_envelope,
    format_event_key,
    task_mapping,
)
from dibaso_workflows.contracts.statuses import TERMINAL_RUN_STATUSES, TaskStatus
from dibaso_workflows.runtime import (
    _SATISFIED_STATUSES,
    compute_ready_tasks,
    compute_retry_at,
    evaluate_gateway,
    forward_reached,
    loop_body_task_nodes,
    loop_continue_exit_targets,
    select_gateway_branch,
)

_SYSTEM_CLOCK = SystemClock()
_HEARTBEAT_TIMEOUT_SECONDS = 300

_FAIL_SQL = {
    TaskStatus.RETRY_WAIT: """
    UPDATE workflow.biz_task_instance
    SET status = 'RETRY_WAIT', retry_at = $2, last_error = $3, last_error_json = $4
    WHERE task_id = $1
    """,
    TaskStatus.FAILED: """
    UPDATE workflow.biz_task_instance
    SET status = 'FAILED', ended_at = $2, last_error = $3, last_error_json = $4
    WHERE task_id = $1
    """,
}


def _dump(value: Any) -> str | None:
    return None if value is None else json.dumps(value)


def load_json(value: Any) -> Any:
    return json.loads(value) if isinstance(value, str) else value


@log_call("claim_ready_tasks")
async def claim_ready_tasks(pool: Any, ctx: SecurityContext, limit: int) -> list[dict]:
    """Atomically move up to ``limit`` due QUEUED/RETRY_WAIT tasks to RUNNING and return them."""
    sql = """
    WITH due AS (
        SELECT task_id FROM workflow.biz_task_instance
        WHERE status = ANY($2::text[])
          AND (retry_at IS NULL OR retry_at <= now())
        ORDER BY priority DESC, created_at ASC
        LIMIT $1
        FOR UPDATE SKIP LOCKED
    )
    UPDATE workflow.biz_task_instance t
    SET status = 'RUNNING'
    FROM due, workflow.biz_workflow_run r, workflow.biz_workflow_definition d
    WHERE t.task_id = due.task_id AND r.run_id = t.run_id AND d.workflow_id = r.workflow_id
    RETURNING t.task_id, t.run_id, t.node_key, t.status, t.actor_kind, t.assignee_kind,
              t.assignee_ref, t.attempt, t.max_attempts, t.retry_policy_json,
              t.timeout_seconds, t.input_json, t.tenant_id, d.source_kind
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, limit, [TaskStatus.QUEUED, TaskStatus.RETRY_WAIT])
    return [dict(r) for r in rows]


@log_call("start_task_attempt")
async def start_task_attempt(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    tenant_id: uuid.UUID,
    executor_id: str | None = None,
) -> dict:
    """Count a new attempt on the task and open its ``biz_task_attempt`` row with a first heartbeat."""
    now = _SYSTEM_CLOCK.now()
    sql_update = """
    UPDATE workflow.biz_task_instance
    SET status = 'RUNNING',
        attempt = attempt + 1,
        started_at = COALESCE(started_at, $2),
        timeout_at = CASE
            WHEN timeout_seconds IS NOT NULL
            THEN $2 + make_interval(secs => timeout_seconds)
            ELSE NULL
        END
    WHERE task_id = $1
    RETURNING attempt
    """
    sql_insert = """
    INSERT INTO workflow.biz_task_attempt
        (tenant_id, task_id, attempt_no, started_at, last_heartbeat_at, executor_id, status)
    VALUES ($1, $2, $3, $4, $4, $5, 'RUNNING')
    RETURNING attempt_id
    """
    async with rls_connection(pool, ctx) as conn:
        attempt_no = await conn.fetchval(sql_update, task_id, now)
        attempt_id = await conn.fetchval(
            sql_insert, tenant_id, task_id, attempt_no, now, executor_id
        )
    return {"attempt_id": attempt_id, "attempt_no": attempt_no}


@log_call("complete_task")
async def complete_task(
    pool: Any, ctx: SecurityContext, task_id: uuid.UUID, output_json: dict | None = None
) -> None:
    """Mark the task and its latest open attempt COMPLETED."""
    now = _SYSTEM_CLOCK.now()
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'COMPLETED', ended_at = $2, output_json = $3
    WHERE task_id = $1
    """
    sql_attempt = """
    UPDATE workflow.biz_task_attempt
    SET status = 'COMPLETED', ended_at = $2
    WHERE attempt_id = (
        SELECT attempt_id FROM workflow.biz_task_attempt
        WHERE task_id = $1 AND ended_at IS NULL
        ORDER BY attempt_no DESC LIMIT 1
    )
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, task_id, now, _dump(output_json))
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_attempt, task_id, now)


@log_call("fail_task")
async def fail_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    error: str,
    error_json: dict | None = None,
    *,
    clock: Clock = _SYSTEM_CLOCK,
    jitter: JitterSource | None = None,
) -> TaskStatus:
    """RETRY_WAIT with a persisted ``retry_at`` while the retry policy allows, else FAILED; closes open attempts."""
    now = clock.now()
    sql_read = """
    SELECT attempt, max_attempts, retry_policy_json
    FROM workflow.biz_task_instance
    WHERE task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql_read, task_id)

    if row["attempt"] < row["max_attempts"] and row["retry_policy_json"]:
        policy = RetryPolicy.model_validate_json(row["retry_policy_json"])
        new_status = TaskStatus.RETRY_WAIT
        at = compute_retry_at(policy, row["attempt"], now=now, jitter=jitter or RandomJitter())
    else:
        new_status, at = TaskStatus.FAILED, now
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(_FAIL_SQL[new_status], task_id, at, error, _dump(error_json))

    sql_attempt = """
    UPDATE workflow.biz_task_attempt
    SET status = $2, ended_at = $3
    WHERE task_id = $1 AND ended_at IS NULL
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_attempt, task_id, str(new_status), now)
    return new_status


@log_call("timeout_tasks")
async def timeout_tasks(pool: Any, ctx: SecurityContext) -> list[uuid.UUID]:
    """Mark RUNNING tasks past their ``timeout_at`` TIMED_OUT."""
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'TIMED_OUT', ended_at = $1
    WHERE status = 'RUNNING' AND timeout_at IS NOT NULL AND timeout_at <= $1
    RETURNING task_id
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, _SYSTEM_CLOCK.now())
    return [row["task_id"] for row in rows]


@log_call("emit_run_event")
async def emit_run_event(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    event_type: str,
    task_id: uuid.UUID | None = None,
    from_status: str | None = None,
    to_status: str | None = None,
    actor: str | None = None,
    data_json: dict | None = None,
    event_key: str | None = None,
    node_key: str | None = None,
    attempt_no: int | None = None,
) -> uuid.UUID | None:
    """Append a ``biz_run_event``; None when its ``event_key`` already exists (at-least-once executors)."""
    if event_key is None and node_key is not None and attempt_no is not None:
        event_key = format_event_key(run_id, node_key, attempt_no, event_type)
    sql = """
    INSERT INTO workflow.biz_run_event
        (tenant_id, run_id, task_id, event_type, from_status, to_status,
         actor, data_json, event_key, source_engine, node_key, attempt_no)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, 'native', $10, $11)
    ON CONFLICT (tenant_id, run_id, event_key) WHERE event_key IS NOT NULL
        DO NOTHING
    RETURNING event_id
    """
    async with rls_connection(pool, ctx) as conn:
        return await conn.fetchval(
            sql,
            tenant_id,
            run_id,
            task_id,
            event_type,
            from_status,
            to_status,
            actor,
            _dump(data_json),
            event_key,
            node_key,
            attempt_no,
        )


@log_call("heartbeat_task_attempt")
async def heartbeat_task_attempt(
    pool: Any, ctx: SecurityContext, attempt_id: uuid.UUID, *, clock: Clock = _SYSTEM_CLOCK
) -> None:
    sql = "UPDATE workflow.biz_task_attempt SET last_heartbeat_at = $2 WHERE attempt_id = $1"
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, attempt_id, clock.now())


@log_call("sweep_stuck_heartbeats")
async def sweep_stuck_heartbeats(
    pool: Any, ctx: SecurityContext, *, clock: Clock = _SYSTEM_CLOCK
) -> list[dict]:
    """Fail RUNNING attempts whose heartbeat is older than their timeout and fail or retry their task."""
    sql = """
    UPDATE workflow.biz_task_attempt a
    SET status = 'FAILED', ended_at = $1
    FROM workflow.biz_task_instance t
    WHERE t.task_id = a.task_id
      AND a.status = 'RUNNING'
      AND t.status = 'RUNNING'
      AND a.last_heartbeat_at < $1::timestamptz - make_interval(secs =>
          COALESCE(a.heartbeat_timeout_seconds, $2))
    RETURNING t.task_id, t.run_id, t.tenant_id, t.node_key,
              COALESCE(a.heartbeat_timeout_seconds, $2) AS timeout_seconds
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, clock.now(), _HEARTBEAT_TIMEOUT_SECONDS)
    swept = []
    for r in rows:
        status = await fail_task(
            pool,
            ctx,
            r["task_id"],
            "WF_HEARTBEAT_TIMEOUT",
            {"node": r["node_key"], "timeout_seconds": r["timeout_seconds"]},
            clock=clock,
        )
        swept.append({**dict(r), "status": status})
    return swept


@log_call("request_run_cancellation")
async def request_run_cancellation(
    pool: Any, ctx: SecurityContext, run_id: uuid.UUID, *, actor: str | None = None
) -> bool:
    """Flag a live run for cancellation; False if it is terminal or already flagged."""
    sql = """
    UPDATE workflow.biz_workflow_run
    SET cancellation_requested_at = $2,
        cancellation_requested_by = $3
    WHERE run_id = $1
      AND cancellation_requested_at IS NULL
      AND status <> ALL($4::text[])
    RETURNING run_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql, run_id, _SYSTEM_CLOCK.now(), actor, list(TERMINAL_RUN_STATUSES)
        )
    return row is not None


@log_call("is_run_cancellation_requested")
async def is_run_cancellation_requested(pool: Any, ctx: SecurityContext, run_id: uuid.UUID) -> bool:
    sql = """
    SELECT cancellation_requested_at IS NOT NULL
    FROM workflow.biz_workflow_run
    WHERE run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        return bool(await conn.fetchval(sql, run_id))


async def _queue_task(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    node: TaskNode,
    iteration: int,
    run_input: dict,
    upstream: dict,
) -> bool:
    sql_task = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, iteration, status, actor_kind,
         assignee_kind, assignee_ref, max_attempts, retry_policy_json,
         timeout_seconds, input_json, created_by)
    VALUES ($1, $2, $3, $4, 'QUEUED', $5, $6, $7, $8, $9, $10, $11, 'scheduler')
    ON CONFLICT (tenant_id, run_id, node_key, iteration) DO NOTHING
    RETURNING task_id
    """
    sql_event = """
    INSERT INTO workflow.biz_run_event
        (tenant_id, run_id, task_id, event_type, to_status, actor,
         event_key, source_engine, node_key, attempt_no)
    VALUES ($1, $2, $3, 'TASK_QUEUED', 'QUEUED', 'scheduler', $4, 'native', $5, $6)
    ON CONFLICT (tenant_id, run_id, event_key) WHERE event_key IS NOT NULL
        DO NOTHING
    """
    retry = node.retry_policy
    input_json = build_task_input_envelope(
        task_kind=node.task_kind,
        mapping=task_mapping(node),
        run_input=run_input,
        upstream=upstream,
    )
    async with rls_connection(pool, ctx) as conn:
        task_id = await conn.fetchval(
            sql_task,
            tenant_id,
            run_id,
            node.node_key,
            iteration,
            node.actor_kind,
            node.assignee_kind,
            node.assignee_ref,
            retry.max_attempts if retry else 3,
            _dump(retry.model_dump() if retry else None),
            node.timeout_policy.timeout_seconds if node.timeout_policy else None,
            json.dumps(input_json),
        )
        if task_id is None:
            return False
        await conn.execute(
            sql_event,
            tenant_id,
            run_id,
            task_id,
            format_event_key(run_id, node.node_key, iteration, "TASK_QUEUED"),
            node.node_key,
            iteration,
        )
    return True


def run_context(
    task_rows: list[Any], run_input: dict[str, Any]
) -> tuple[dict[str, list[Any]], dict[str, Any], dict[str, Any]]:
    """Task rows by node in iteration order, the upstream outputs, and the CEL context: the run input plus, per node, its latest satisfied output's keys, ``last`` and ``accumulated``."""
    rows_by_node: dict[str, list[Any]] = {}
    for r in sorted(task_rows, key=lambda x: x["iteration"]):
        rows_by_node.setdefault(r["node_key"], []).append(r)
    upstream: dict[str, Any] = {}
    for nk, rows in rows_by_node.items():
        accumulated = [
            load_json(r["output_json"]) or {}
            for r in rows
            if TaskStatus(r["status"]) in _SATISFIED_STATUSES
        ]
        if accumulated:
            last = accumulated[-1]
            upstream[nk] = {
                **(last if isinstance(last, dict) else {"value": last}),
                "last": last,
                "accumulated": accumulated,
            }
    return rows_by_node, upstream, {**run_input, "inputs": run_input, **upstream}


@log_call("materialize_next_tasks")
async def materialize_next_tasks(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    tenant_id: uuid.UUID,
    compiled: CompiledWorkflow,
) -> list[str]:
    """Decide reached gateways, advance loops and queue newly ready tasks under the context of ``run_context``; idempotent, no-op once cancelled."""
    if await is_run_cancellation_requested(pool, ctx, run_id):
        return []

    async with rls_connection(pool, ctx) as conn:
        task_rows = await conn.fetch(
            "SELECT node_key, iteration, status, output_json "
            "FROM workflow.biz_task_instance WHERE run_id = $1",
            run_id,
        )
        run_input = (
            load_json(
                await conn.fetchval(
                    "SELECT input_json FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
                )
            )
            or {}
        )
        event_rows = await conn.fetch(
            "SELECT node_key, attempt_no, event_type, data_json FROM workflow.biz_run_event "
            "WHERE run_id = $1 AND event_type IN ('GATEWAY_DECISION', 'LOOP_CONTINUE', 'LOOP_EXIT')",
            run_id,
        )

    rows_by_node, upstream, context_json = run_context(task_rows, run_input)
    task_statuses = {nk: TaskStatus(rows[-1]["status"]) for nk, rows in rows_by_node.items()}
    max_iteration = {nk: rows[-1]["iteration"] for nk, rows in rows_by_node.items()}

    gateway_decisions: dict[str, str] = {}
    decided_loop_iters: set[tuple[str, int]] = set()
    for r in event_rows:
        if r["node_key"] is None:
            continue
        if r["event_type"] == "GATEWAY_DECISION":
            if (chosen := (load_json(r["data_json"]) or {}).get("chosen")) is not None:
                gateway_decisions[r["node_key"]] = str(chosen)
        elif r["attempt_no"] is not None:
            decided_loop_iters.add((r["node_key"], int(r["attempt_no"])))

    async def emit(event_type: str, node_key: str, attempt_no: int | None, data: dict) -> None:
        await emit_run_event(
            pool,
            ctx,
            tenant_id=tenant_id,
            run_id=run_id,
            event_type=event_type,
            actor="scheduler",
            node_key=node_key,
            attempt_no=attempt_no,
            data_json=data,
            event_key=format_event_key(run_id, node_key, attempt_no or 0, event_type),
        )

    gateways = [
        nk for nk in compiled.topological_order if isinstance(compiled.nodes[nk], GatewayNode)
    ]
    changed = True
    while changed:
        changed = False
        reached = forward_reached(task_statuses, compiled, gateway_decisions)
        for nk in gateways:
            if nk not in reached or nk in gateway_decisions:
                continue
            out_edges = [e for e in compiled.definition.edges if e.from_node == nk]
            target = select_gateway_branch(compiled.nodes[nk], out_edges, context_json)
            if target is not None:
                gateway_decisions[nk] = target
                await emit("GATEWAY_DECISION", nk, None, {"chosen": target})
                changed = True

    inserted: list[str] = []
    for nk in gateways:
        node = compiled.nodes[nk]
        if node.gateway_type != "loop":
            continue
        reached = forward_reached(task_statuses, compiled, gateway_decisions)
        body = loop_body_task_nodes(compiled, nk)
        if nk not in reached or nk in gateway_decisions or not body:
            continue
        body_iters = {max_iteration.get(b) for b in body}
        if None in body_iters or len(body_iters) != 1:
            continue
        cur_iter = int(body_iters.pop())
        if (
            not all(task_statuses.get(b) in _SATISFIED_STATUSES for b in body)
            or (nk, cur_iter) in decided_loop_iters
        ):
            continue

        if evaluate_gateway(node, context_json) == "continue":
            for b in body:
                if await _queue_task(
                    pool,
                    ctx,
                    tenant_id=tenant_id,
                    run_id=run_id,
                    node=compiled.nodes[b],
                    iteration=cur_iter + 1,
                    run_input=run_input,
                    upstream=upstream,
                ):
                    inserted.append(b)
            await emit(
                "LOOP_CONTINUE",
                nk,
                cur_iter,
                {"iteration": cur_iter, "next_iteration": cur_iter + 1},
            )
        else:
            _, exit_target = loop_continue_exit_targets(compiled, nk)
            if exit_target is not None:
                gateway_decisions[nk] = exit_target
                await emit_run_event(
                    pool,
                    ctx,
                    tenant_id=tenant_id,
                    run_id=run_id,
                    event_type="GATEWAY_DECISION",
                    actor="scheduler",
                    node_key=nk,
                    data_json={"chosen": exit_target},
                    event_key=format_event_key(run_id, nk, cur_iter, "GATEWAY_DECISION"),
                )
            await emit("LOOP_EXIT", nk, cur_iter, {"iteration": cur_iter})
        decided_loop_iters.add((nk, cur_iter))

    for node_key in compute_ready_tasks(task_statuses, compiled, gateway_decisions):
        if await _queue_task(
            pool,
            ctx,
            tenant_id=tenant_id,
            run_id=run_id,
            node=compiled.nodes[node_key],
            iteration=0,
            run_input=run_input,
            upstream=upstream,
        ):
            inserted.append(node_key)
    return inserted
