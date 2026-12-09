"""Scheduler primitives — DB-aware but service-agnostic.

Handles task claiming via SELECT FOR UPDATE SKIP LOCKED, attempt tracking,
task completion/failure, timeout sweeps, and run event emission.

This module IS allowed to call wall-clock and random sources, because it
sits on the *boundary* between the deterministic runtime and persisted
state — its job is to read the clock once, persist the chosen timestamp,
and feed it to :mod:`dibaso_workflows.runtime` helpers as an explicit
argument.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.clock import Clock, JitterSource, RandomJitter, SystemClock
from dibaso_workflows.contracts.dsl import RetryPolicy
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.contracts.statuses import TERMINAL_RUN_STATUSES, TaskStatus
from dibaso_workflows.runtime import compute_retry_at

_DEFAULT_CLOCK: Clock = SystemClock()
_DEFAULT_JITTER: JitterSource = RandomJitter()


@log_call("claim_ready_tasks")
async def claim_ready_tasks(
    pool: Any,
    ctx: SecurityContext,
    limit: int = 10,
) -> list[dict]:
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
    trace_id: str | None = None,
) -> dict:
    """Increment attempt count and create a biz_task_attempt row."""
    now = datetime.now(UTC)

    # Update task to RUNNING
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
        (tenant_id, task_id, attempt_no, started_at, last_heartbeat_at, executor_id, trace_id,
         status)
    VALUES ($1, $2, $3, $4, $4, $5, $6, 'RUNNING')
    RETURNING attempt_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql_update, task_id, now)
        attempt_no = row["attempt"]
        attempt_row = await conn.fetchrow(
            sql_insert,
            tenant_id,
            task_id,
            attempt_no,
            now,
            executor_id,
            trace_id,
        )
    return {"attempt_id": attempt_row["attempt_id"], "attempt_no": attempt_no}


@log_call("complete_task")
async def complete_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    output_json: dict | None = None,
) -> None:
    """Mark a task as COMPLETED."""
    now = datetime.now(UTC)
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'COMPLETED', ended_at = $2, output_json = $3
    WHERE task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            sql,
            task_id,
            now,
            json.dumps(output_json) if output_json is not None else None,
        )

    # Also close the latest attempt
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
        await conn.execute(sql_attempt, task_id, now)


@log_call("fail_task")
async def fail_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    error: str,
    error_json: dict | None = None,
    *,
    clock: Clock | None = None,
    jitter: JitterSource | None = None,
) -> TaskStatus:
    """Fail a task. If retries remain, set RETRY_WAIT; otherwise FAILED.

    The chosen ``retry_at`` is computed once from the supplied ``clock`` and
    ``jitter`` (or process defaults) and persisted before being consulted
    again — pure runtime helpers never re-read wall clock.
    """
    clock = clock or _DEFAULT_CLOCK
    jitter = jitter or _DEFAULT_JITTER
    now = clock.now()

    # Read current state
    sql_read = """
    SELECT attempt, max_attempts, retry_policy_json
    FROM workflow.biz_task_instance
    WHERE task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql_read, task_id)

    attempt = row["attempt"]
    max_attempts = row["max_attempts"]
    retry_policy_json = row["retry_policy_json"]

    if attempt < max_attempts and retry_policy_json:
        policy = RetryPolicy.model_validate_json(retry_policy_json)
        retry_at = compute_retry_at(policy, attempt, now=now, jitter=jitter)
        new_status = TaskStatus.RETRY_WAIT
        sql_update = """
        UPDATE workflow.biz_task_instance
        SET status = 'RETRY_WAIT', retry_at = $2, last_error = $3, last_error_json = $4
        WHERE task_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(
                sql_update,
                task_id,
                retry_at,
                error,
                json.dumps(error_json) if error_json is not None else None,
            )
    else:
        new_status = TaskStatus.FAILED
        sql_update = """
        UPDATE workflow.biz_task_instance
        SET status = 'FAILED', ended_at = $2, last_error = $3, last_error_json = $4
        WHERE task_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(
                sql_update,
                task_id,
                now,
                error,
                json.dumps(error_json) if error_json is not None else None,
            )

    # Close the latest attempt
    sql_attempt = """
    UPDATE workflow.biz_task_attempt
    SET status = $2, ended_at = $3
    WHERE task_id = $1 AND ended_at IS NULL
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_attempt, task_id, str(new_status), now)

    return new_status


@log_call("timeout_tasks")
async def timeout_tasks(
    pool: Any,
    ctx: SecurityContext,
) -> list[uuid.UUID]:
    """Find and mark RUNNING tasks with timeout_at <= now() as TIMED_OUT."""
    now = datetime.now(UTC)
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = 'TIMED_OUT', ended_at = $1
    WHERE status = 'RUNNING' AND timeout_at IS NOT NULL AND timeout_at <= $1
    RETURNING task_id
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, now)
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
    trace_id: str | None = None,
    event_key: str | None = None,
    node_key: str | None = None,
    attempt_no: int | None = None,
    source_engine: str = "native",
) -> uuid.UUID | None:
    """Append an event to ``biz_run_event``.

    If ``event_key`` is supplied and it collides with an existing row
    (idempotency guard) this function returns ``None`` instead of raising —
    the duplicate is the expected outcome of an at-least-once executor.
    """
    if event_key is None and node_key is not None and attempt_no is not None:
        from dibaso_workflows.contracts.engine import format_event_key

        event_key = format_event_key(run_id, node_key, attempt_no, event_type)

    sql = """
    INSERT INTO workflow.biz_run_event
        (tenant_id, run_id, task_id, event_type, from_status, to_status,
         actor, data_json, trace_id, event_key, source_engine,
         node_key, attempt_no)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
    ON CONFLICT (tenant_id, run_id, event_key) WHERE event_key IS NOT NULL
        DO NOTHING
    RETURNING event_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            tenant_id,
            run_id,
            task_id,
            event_type,
            from_status,
            to_status,
            actor,
            json.dumps(data_json) if data_json is not None else None,
            trace_id,
            event_key,
            source_engine,
            node_key,
            attempt_no,
        )
    return row["event_id"] if row else None


@log_call("heartbeat_task_attempt")
async def heartbeat_task_attempt(
    pool: Any,
    ctx: SecurityContext,
    attempt_id: uuid.UUID,
    *,
    clock: Clock | None = None,
) -> None:
    """Update ``last_heartbeat_at`` for a running task attempt."""
    clock = clock or _DEFAULT_CLOCK
    sql = """
    UPDATE workflow.biz_task_attempt
    SET last_heartbeat_at = $2
    WHERE attempt_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, attempt_id, clock.now())


@log_call("sweep_stuck_heartbeats")
async def sweep_stuck_heartbeats(
    pool: Any,
    ctx: SecurityContext,
    *,
    default_timeout_seconds: int = 300,
    clock: Clock | None = None,
) -> list[dict]:
    """Fail RUNNING attempts whose heartbeat is older than their timeout and fail or retry their task."""
    clock = clock or _DEFAULT_CLOCK
    now = clock.now()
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
        rows = await conn.fetch(sql, now, default_timeout_seconds)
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
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    *,
    actor: str | None = None,
    clock: Clock | None = None,
) -> bool:
    """Mark a run as cancellation-requested. Idempotent: returns ``False`` if
    the run was already cancellation-requested or already terminal."""
    clock = clock or _DEFAULT_CLOCK
    now = clock.now()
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
        row = await conn.fetchrow(sql, run_id, now, actor, list(TERMINAL_RUN_STATUSES))
    return row is not None


@log_call("is_run_cancellation_requested")
async def is_run_cancellation_requested(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
) -> bool:
    """Quick predicate used by the scheduler before materializing new tasks."""
    sql = """
    SELECT cancellation_requested_at IS NOT NULL AS requested
    FROM workflow.biz_workflow_run
    WHERE run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, run_id)
    return bool(row and row["requested"])


@log_call("materialize_next_tasks")
async def materialize_next_tasks(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    tenant_id: uuid.UUID,
    compiled,  # CompiledWorkflow — typed as Any to avoid import cycle at call sites
    *,
    actor: str = "scheduler",
    clock: Clock | None = None,
) -> list[str]:
    """Insert ``biz_task_instance`` rows for nodes that are now ready.

    Gateway-aware: when a gateway becomes reachable (its predecessor task has
    completed/approved), its outgoing branch is selected by evaluating the
    edge ``condition_cel`` against the run context (run input + completed task
    outputs), the decision is recorded as an append-only ``GATEWAY_DECISION``
    event, and only the chosen downstream branch is materialized.

    Idempotent under the ``(tenant_id, run_id, node_key, iteration)`` unique
    constraint on ``biz_task_instance``. Respects the run's
    ``cancellation_requested_at`` flag. Returns newly inserted ``node_key``s.
    """
    from dibaso_workflows.contracts.dsl import GatewayNode, TaskNode
    from dibaso_workflows.runtime import (
        compute_ready_tasks,
        evaluate_gateway,
        forward_reached,
        loop_body_task_nodes,
        loop_continue_exit_targets,
        select_gateway_branch,
    )

    clock = clock or _DEFAULT_CLOCK
    now = clock.now()

    # Cancellation gate
    if await is_run_cancellation_requested(pool, ctx, run_id):
        return []

    # Read current task statuses + completed outputs + the run input.
    sql_tasks = """
    SELECT node_key, iteration, status, output_json
    FROM workflow.biz_task_instance WHERE run_id = $1
    """
    sql_run = "SELECT input_json FROM workflow.biz_workflow_run WHERE run_id = $1"
    sql_decisions = """
    SELECT node_key, data_json FROM workflow.biz_run_event
    WHERE run_id = $1 AND event_type = 'GATEWAY_DECISION'
    """
    sql_loop_events = """
    SELECT node_key, attempt_no, event_type FROM workflow.biz_run_event
    WHERE run_id = $1 AND event_type IN ('LOOP_CONTINUE', 'LOOP_EXIT')
    """
    async with rls_connection(pool, ctx) as conn:
        task_rows = await conn.fetch(sql_tasks, run_id)
        run_row = await conn.fetchrow(sql_run, run_id)
        decision_rows = await conn.fetch(sql_decisions, run_id)
        loop_event_rows = await conn.fetch(sql_loop_events, run_id)

    _SATISFIED = (TaskStatus.COMPLETED, TaskStatus.APPROVED, TaskStatus.REJECTED)

    # Group rows by node_key: the latest iteration drives readiness; all
    # satisfied iterations feed the accumulation context (I2 / FIT-GAP-07).
    rows_by_node: dict[str, list[Any]] = {}
    for r in task_rows:
        rows_by_node.setdefault(r["node_key"], []).append(r)

    task_statuses: dict[str, TaskStatus] = {}
    max_iteration: dict[str, int] = {}
    for nk, rows in rows_by_node.items():
        latest = max(rows, key=lambda x: x["iteration"])
        task_statuses[nk] = TaskStatus(latest["status"])
        max_iteration[nk] = latest["iteration"]

    # Accumulation context: each node maps to its last output's keys (flat,
    # backward-compatible) PLUS ``last`` and ``accumulated`` (the ordered list
    # of every satisfied iteration's output) so CEL list macros can aggregate
    # across loop iterations, e.g. ``sum(robot_pick.accumulated.map(o, o.qty))``.
    upstream: dict[str, Any] = {}
    for nk, rows in rows_by_node.items():
        accumulated: list[Any] = []
        for r in sorted(rows, key=lambda x: x["iteration"]):
            if TaskStatus(r["status"]) in _SATISFIED:
                out = r["output_json"]
                if isinstance(out, str):
                    out = json.loads(out)
                accumulated.append(out or {})
        if not accumulated:
            continue
        last = accumulated[-1]
        node_ctx: dict[str, Any] = dict(last) if isinstance(last, dict) else {"value": last}
        node_ctx["last"] = last
        node_ctx["accumulated"] = accumulated
        upstream[nk] = node_ctx

    run_input = run_row["input_json"] if run_row else None
    if isinstance(run_input, str):
        run_input = json.loads(run_input)
    run_input = run_input or {}

    # CEL context: run inputs at top level, an ``inputs`` alias, and each
    # completed node's output addressable by node_key (e.g. static_admission.verdict).
    context_json: dict[str, Any] = {**run_input, "inputs": run_input, **upstream}

    gateway_decisions: dict[str, str] = {}
    for r in decision_rows:
        data = r["data_json"]
        if isinstance(data, str):
            data = json.loads(data)
        chosen = (data or {}).get("chosen")
        if r["node_key"] is not None and chosen is not None:
            gateway_decisions[r["node_key"]] = str(chosen)

    # Loop decisions already taken, keyed (gateway_node_key, iteration).
    decided_loop_iters: set[tuple[str, int]] = set()
    for r in loop_event_rows:
        if r["node_key"] is not None and r["attempt_no"] is not None:
            decided_loop_iters.add((r["node_key"], int(r["attempt_no"])))

    # Resolve any newly-reachable, undecided gateways to a fixpoint, recording
    # each decision as an append-only event.
    from dibaso_workflows.contracts.engine import format_event_key

    edges = compiled.definition.edges
    changed = True
    while changed:
        changed = False
        reached = forward_reached(task_statuses, compiled, gateway_decisions)
        for nk in compiled.topological_order:
            node = compiled.nodes[nk]
            if not isinstance(node, GatewayNode):
                continue
            if nk not in reached or nk in gateway_decisions:
                continue
            out_edges = [e for e in edges if e.from_node == nk]
            target = select_gateway_branch(node, out_edges, context_json)
            if target is None:
                continue
            gateway_decisions[nk] = target
            event_key = format_event_key(run_id, nk, 0, "GATEWAY_DECISION")
            await emit_run_event(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                event_type="GATEWAY_DECISION",
                actor=actor,
                node_key=nk,
                data_json={"chosen": target},
                event_key=event_key,
            )
            changed = True

    inserted: list[str] = []

    # ── Loop gateways (I2 / FIT-GAP-07) ───────────────────────────────────
    # A loop gateway re-materializes its (single-node) body at the next
    # iteration while ``loop_condition_cel`` holds, accumulating each
    # iteration's output. When the condition is false it records the exit
    # branch as a normal gateway decision so the DAG proceeds past the loop.
    sql_loop_insert = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, iteration, status, actor_kind,
         assignee_kind, assignee_ref, max_attempts, retry_policy_json,
         timeout_seconds, input_json, created_by)
    VALUES ($1, $2, $3, $4, 'QUEUED', $5, $6, $7, $8, $9, $10, $11, $12)
    ON CONFLICT (tenant_id, run_id, node_key, iteration) DO NOTHING
    RETURNING task_id, node_key
    """
    for nk in compiled.topological_order:
        node = compiled.nodes[nk]
        if not isinstance(node, GatewayNode) or node.gateway_type != "loop":
            continue
        reached = forward_reached(task_statuses, compiled, gateway_decisions)
        if nk not in reached or nk in gateway_decisions:
            continue
        body = loop_body_task_nodes(compiled, nk)
        if not body:
            continue
        # Body must be fully materialized, iteration-aligned, and satisfied.
        body_iters = [max_iteration.get(b) for b in body]
        if any(i is None for i in body_iters) or len(set(body_iters)) != 1:
            continue
        cur_iter = int(body_iters[0])
        if not all(task_statuses.get(b) in _SATISFIED for b in body):
            continue
        if (nk, cur_iter) in decided_loop_iters:
            continue

        branch = evaluate_gateway(node, context_json)  # "continue" | "exit"
        if branch == "continue":
            new_iter = cur_iter + 1
            for b in body:
                b_node = compiled.nodes[b]
                retry_policy_json = (
                    b_node.retry_policy.model_dump() if b_node.retry_policy else None
                )
                timeout_seconds = (
                    b_node.timeout_policy.timeout_seconds if b_node.timeout_policy else None
                )
                max_attempts = b_node.retry_policy.max_attempts if b_node.retry_policy else 3
                body_input = build_task_input_envelope(
                    task_kind=b_node.task_kind,
                    mapping=dict(b_node.input_mapping) if b_node.input_mapping else {},
                    run_input=run_input,
                    upstream=upstream,
                )
                async with rls_connection(pool, ctx) as conn:
                    row = await conn.fetchrow(
                        sql_loop_insert,
                        tenant_id,
                        run_id,
                        b,
                        new_iter,
                        b_node.actor_kind,
                        b_node.assignee_kind,
                        b_node.assignee_ref,
                        max_attempts,
                        json.dumps(retry_policy_json) if retry_policy_json is not None else None,
                        timeout_seconds,
                        json.dumps(body_input),
                        actor,
                    )
                if row is not None:
                    inserted.append(b)
                    await emit_run_event(
                        pool,
                        ctx,
                        tenant_id=tenant_id,
                        run_id=run_id,
                        task_id=row["task_id"],
                        event_type="TASK_QUEUED",
                        to_status="QUEUED",
                        actor=actor,
                        node_key=b,
                        attempt_no=new_iter,
                        event_key=format_event_key(run_id, b, new_iter, "TASK_QUEUED"),
                    )
            await emit_run_event(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                event_type="LOOP_CONTINUE",
                actor=actor,
                node_key=nk,
                attempt_no=cur_iter,
                data_json={"iteration": cur_iter, "next_iteration": new_iter},
                event_key=format_event_key(run_id, nk, cur_iter, "LOOP_CONTINUE"),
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
                    actor=actor,
                    node_key=nk,
                    data_json={"chosen": exit_target},
                    event_key=format_event_key(run_id, nk, cur_iter, "GATEWAY_DECISION"),
                )
            await emit_run_event(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                event_type="LOOP_EXIT",
                actor=actor,
                node_key=nk,
                attempt_no=cur_iter,
                data_json={"iteration": cur_iter},
                event_key=format_event_key(run_id, nk, cur_iter, "LOOP_EXIT"),
            )
        decided_loop_iters.add((nk, cur_iter))

    ready = compute_ready_tasks(task_statuses, compiled, gateway_decisions)
    if not ready:
        return inserted

    sql_insert = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, iteration, status, actor_kind,
         assignee_kind, assignee_ref, max_attempts, retry_policy_json,
         timeout_seconds, input_json, created_by)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13)
    ON CONFLICT (tenant_id, run_id, node_key, iteration) DO NOTHING
    RETURNING task_id, node_key
    """
    sql_event_task = """
    INSERT INTO workflow.biz_run_event
        (tenant_id, run_id, task_id, event_type, to_status, actor,
         event_key, source_engine, node_key, attempt_no)
    VALUES ($1, $2, $3, 'TASK_QUEUED', 'QUEUED', $4, $5, 'native', $6, 0)
    ON CONFLICT (tenant_id, run_id, event_key) WHERE event_key IS NOT NULL
        DO NOTHING
    """
    for node_key in ready:
        node = compiled.nodes[node_key]
        if not isinstance(node, TaskNode):
            continue
        retry_policy_json = node.retry_policy.model_dump() if node.retry_policy else None
        timeout_seconds = node.timeout_policy.timeout_seconds if node.timeout_policy else None
        max_attempts = node.retry_policy.max_attempts if node.retry_policy else 3
        # Canonical task-input envelope (FIT-GAP-03): identical shape for root
        # and downstream tasks so handlers do not special-case position.
        input_json = build_task_input_envelope(
            task_kind=node.task_kind,
            mapping=dict(node.input_mapping) if node.input_mapping else {},
            run_input=run_input,
            upstream=upstream,
        )

        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(
                sql_insert,
                tenant_id,
                run_id,
                node_key,
                0,
                "QUEUED",
                node.actor_kind,
                node.assignee_kind,
                node.assignee_ref,
                max_attempts,
                json.dumps(retry_policy_json) if retry_policy_json is not None else None,
                timeout_seconds,
                json.dumps(input_json),
                actor,
            )
            if row is None:
                continue
            event_key = format_event_key(run_id, node_key, 0, "TASK_QUEUED")
            await conn.execute(
                sql_event_task,
                tenant_id,
                run_id,
                row["task_id"],
                actor,
                event_key,
                node_key,
            )
            inserted.append(node_key)

    _ = now  # reserved for future event timestamp; reads kept centralized via clock
    return inserted
