"""Workflow background jobs for the job_worker.

Three loops:
  - workflow_trigger_loop: starts new runs based on cron/interval definitions
  - workflow_ready_task_loop: claims and executes runnable tasks
  - workflow_timeout_sweeper_loop: marks timed-out tasks, fails or retries tasks whose heartbeat stopped
"""

from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call, start_named_span
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_setting
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import (
    TERMINAL_RUN_STATUSES,
    TaskStatus,
    WorkflowRunStatus,
)
from dibaso_workflows.executors import get_executor
from dibaso_workflows.notifications import (
    notify_run_completed,
    notify_run_failed,
    notify_task_timed_out,
    notify_task_waiting,
)
from dibaso_workflows.runtime import transition_run_status
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    complete_task,
    emit_run_event,
    fail_task,
    heartbeat_task_attempt,
    materialize_next_tasks,
    start_task_attempt,
    sweep_stuck_heartbeats,
    timeout_tasks,
)

log = logging.getLogger(__name__)

# Worker context for background jobs (no real user)
_WORKER_CTX = SecurityContext(
    subject="worker",
    tenant_id=None,
    principal_id=None,
    principal_type="AGENT",
    roles=frozenset({"agent_identity"}),
    claims={},
)


@log_call("workflow_trigger_loop")
async def workflow_trigger_loop(pool: Any) -> None:
    """Start new runs based on cron/interval definitions. Interval: 5s."""
    interval = float(get_setting("DIBASO_WF_TRIGGER_SECONDS", "5"))

    while True:
        try:
            with start_named_span("worker.wf_trigger", attributes={"service.name": "job-worker"}):
                sql = """
                SELECT workflow_id, tenant_id, slug, version, schedule_json, definition_yaml
                FROM workflow.biz_workflow_definition
                WHERE enabled = true AND schedule_json IS NOT NULL
                """
                async with rls_connection(pool, _WORKER_CTX) as conn:
                    rows = await conn.fetch(sql)

                now = datetime.now(UTC)
                for row in rows:
                    schedule = (
                        json.loads(row["schedule_json"])
                        if isinstance(row["schedule_json"], str)
                        else row["schedule_json"]
                    )
                    if not schedule:
                        continue

                    # Simple interval-based trigger
                    interval_secs = schedule.get("interval_seconds")
                    if interval_secs:
                        idem_key = (
                            f"interval:{row['workflow_id']}:{int(now.timestamp()) // interval_secs}"
                        )
                        sql_check = """
                        SELECT 1 FROM workflow.biz_workflow_run
                        WHERE workflow_id = $1 AND idempotency_key = $2
                        """
                        async with rls_connection(pool, _WORKER_CTX) as conn:
                            exists = await conn.fetchrow(sql_check, row["workflow_id"], idem_key)
                        if exists:
                            continue

                        # Create run
                        ctx = SecurityContext(
                            subject="scheduler",
                            tenant_id=row["tenant_id"],
                            principal_id=None,
                            principal_type="AGENT",
                            roles=frozenset({"agent_identity"}),
                            claims={},
                        )
                        compiled = compile_workflow(row["definition_yaml"])
                        sql_run = """
                        INSERT INTO workflow.biz_workflow_run
                            (tenant_id, workflow_id, slug, version, status, started_at,
                             trigger_kind, idempotency_key, created_by)
                        VALUES ($1, $2, $3, $4, 'QUEUED', $5, 'INTERVAL', $6, 'scheduler')
                        RETURNING run_id
                        """
                        async with rls_connection(pool, ctx) as conn:
                            run_row = await conn.fetchrow(
                                sql_run,
                                row["tenant_id"],
                                row["workflow_id"],
                                row["slug"],
                                row["version"],
                                now,
                                idem_key,
                            )

                        # Create root task
                        root_node = compiled.nodes[compiled.start_node_key]
                        sql_task = """
                        INSERT INTO workflow.biz_task_instance
                            (tenant_id, run_id, node_key, status, actor_kind, created_by)
                        VALUES ($1, $2, $3, 'QUEUED', $4, 'scheduler')
                        """
                        async with rls_connection(pool, ctx) as conn:
                            await conn.execute(
                                sql_task,
                                row["tenant_id"],
                                run_row["run_id"],
                                compiled.start_node_key,
                                getattr(root_node, "actor_kind", "SYSTEM"),
                            )

                        log.info(
                            "wf_interval_trigger",
                            extra={
                                "event": "wf_interval_trigger",
                                "workflow_id": str(row["workflow_id"]),
                                "run_id": str(run_row["run_id"]),
                            },
                        )

        except Exception:
            log.exception("wf_trigger_loop_failed", extra={"event": "wf_trigger_loop_failed"})

        await asyncio.sleep(interval)


@log_call("workflow_ready_task_loop")
async def workflow_ready_task_loop(pool: Any) -> None:
    """Claim and execute runnable tasks. Interval: 1s."""
    interval = float(get_setting("DIBASO_WF_TASK_SECONDS", "1"))
    beat_interval = float(get_setting("DIBASO_WF_HEARTBEAT_SECONDS", "30"))

    while True:
        try:
            with start_named_span(
                "worker.wf_ready_tasks", attributes={"service.name": "job-worker"}
            ):
                while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
                    task = claimed[0]
                    ctx = SecurityContext(
                        subject="worker",
                        tenant_id=task["tenant_id"],
                        principal_id=None,
                        principal_type="AGENT",
                        roles=frozenset({"agent_identity"}),
                        claims={},
                    )

                    attempt_info = await start_task_attempt(
                        pool,
                        ctx,
                        task_id=task["task_id"],
                        tenant_id=task["tenant_id"],
                        executor_id="job-worker",
                    )

                    try:
                        beat = asyncio.create_task(
                            _heartbeat(pool, ctx, attempt_info["attempt_id"], beat_interval)
                        )
                        try:
                            result = await get_executor(_get_task_kind(task)).execute(
                                task=task, run={}, context={}, pool=pool, ctx=ctx
                            )
                        finally:
                            beat.cancel()

                        if result.waiting_status:
                            # Task is waiting for human input/approval or an
                            # asynchronous external callback (robot_call). Persist
                            # any dispatch metadata so the callback can verify the
                            # sequence token on resume.
                            sql_wait = """
                            UPDATE workflow.biz_task_instance
                            SET status = $2,
                                output_json = COALESCE($3, output_json)
                            WHERE task_id = $1
                            """
                            async with rls_connection(pool, ctx) as conn:
                                await conn.execute(
                                    sql_wait,
                                    task["task_id"],
                                    result.waiting_status,
                                    json.dumps(result.output_json)
                                    if result.output_json is not None
                                    else None,
                                )

                            await emit_run_event(
                                pool,
                                ctx,
                                tenant_id=task["tenant_id"],
                                run_id=task["run_id"],
                                task_id=task["task_id"],
                                event_type=f"TASK_{result.waiting_status}",
                                from_status="RUNNING",
                                to_status=result.waiting_status,
                            )

                            await notify_task_waiting(
                                pool,
                                ctx,
                                tenant_id=task["tenant_id"],
                                run_id=task["run_id"],
                                task_id=task["task_id"],
                                node_key=task["node_key"],
                                status=result.waiting_status,
                                assignee_ref=task.get("assignee_ref"),
                            )
                        else:
                            # Task completed
                            await complete_task(pool, ctx, task["task_id"], result.output_json)
                            await emit_run_event(
                                pool,
                                ctx,
                                tenant_id=task["tenant_id"],
                                run_id=task["run_id"],
                                task_id=task["task_id"],
                                event_type="TASK_COMPLETED",
                                from_status="RUNNING",
                                to_status="COMPLETED",
                                node_key=task["node_key"],
                                attempt_no=attempt_info["attempt_no"],
                            )
                            # N2 — progress the DAG by materializing downstream
                            # tasks now that this one is done.
                            await _materialize_downstream(
                                pool,
                                ctx,
                                run_id=task["run_id"],
                                tenant_id=task["tenant_id"],
                            )

                    except NotImplementedError:
                        await fail_task(
                            pool,
                            ctx,
                            task["task_id"],
                            "Not implemented",
                            {"error": "stub_executor"},
                        )
                    except Exception as e:
                        new_status = await fail_task(pool, ctx, task["task_id"], str(e))
                        await emit_run_event(
                            pool,
                            ctx,
                            tenant_id=task["tenant_id"],
                            run_id=task["run_id"],
                            task_id=task["task_id"],
                            event_type="TASK_FAILED",
                            from_status="RUNNING",
                            to_status=str(new_status),
                        )

                    # Check if run status should transition
                    await _update_run_status(pool, ctx, task["run_id"], task["tenant_id"])

        except Exception:
            log.exception("wf_task_loop_failed", extra={"event": "wf_task_loop_failed"})

        await asyncio.sleep(interval)


@log_call("workflow_timeout_sweeper_loop")
async def workflow_timeout_sweeper_loop(pool: Any) -> None:
    """Mark RUNNING tasks as timed out. Interval: 5s."""
    interval = float(get_setting("DIBASO_WF_TIMEOUT_SECONDS", "5"))

    while True:
        try:
            with start_named_span("worker.wf_timeout", attributes={"service.name": "job-worker"}):
                timed_out = await timeout_tasks(pool, _WORKER_CTX)

                for task_id in timed_out:
                    # Get task info for notification
                    sql = """
                    SELECT run_id, node_key, tenant_id
                    FROM workflow.biz_task_instance WHERE task_id = $1
                    """
                    async with rls_connection(pool, _WORKER_CTX) as conn:
                        row = await conn.fetchrow(sql, task_id)

                    if row:
                        ctx = SecurityContext(
                            subject="worker",
                            tenant_id=row["tenant_id"],
                            principal_id=None,
                            principal_type="AGENT",
                            roles=frozenset({"agent_identity"}),
                            claims={},
                        )
                        await emit_run_event(
                            pool,
                            ctx,
                            tenant_id=row["tenant_id"],
                            run_id=row["run_id"],
                            task_id=task_id,
                            event_type="TASK_TIMED_OUT",
                            to_status="TIMED_OUT",
                        )
                        await notify_task_timed_out(
                            pool,
                            ctx,
                            tenant_id=row["tenant_id"],
                            run_id=row["run_id"],
                            task_id=task_id,
                            node_key=row["node_key"],
                        )
                        await _update_run_status(pool, ctx, row["run_id"], row["tenant_id"])

                for row in await sweep_stuck_heartbeats(pool, _WORKER_CTX):
                    ctx = SecurityContext(
                        subject="worker",
                        tenant_id=row["tenant_id"],
                        principal_id=None,
                        principal_type="AGENT",
                        roles=frozenset({"agent_identity"}),
                        claims={},
                    )
                    await emit_run_event(
                        pool,
                        ctx,
                        tenant_id=row["tenant_id"],
                        run_id=row["run_id"],
                        task_id=row["task_id"],
                        event_type="TASK_FAILED",
                        from_status="RUNNING",
                        to_status=str(row["status"]),
                    )
                    await _update_run_status(pool, ctx, row["run_id"], row["tenant_id"])

                if timed_out:
                    log.info(
                        "wf_timeout_sweep",
                        extra={
                            "event": "wf_timeout_sweep",
                            "timed_out_count": len(timed_out),
                        },
                    )

        except Exception:
            log.exception("wf_timeout_loop_failed", extra={"event": "wf_timeout_loop_failed"})

        await asyncio.sleep(interval)


async def _heartbeat(pool: Any, ctx: SecurityContext, attempt_id: Any, interval: float) -> None:
    while True:
        await asyncio.sleep(interval)
        await heartbeat_task_attempt(pool, ctx, attempt_id)


def _get_task_kind(task: dict) -> str:
    """Determine the task_kind from task metadata. Defaults to system_step."""
    input_json = task.get("input_json") or {}
    if isinstance(input_json, str):
        input_json = json.loads(input_json)
    return input_json.get("task_kind", "system_step")


async def _materialize_downstream(
    pool: Any,
    ctx: SecurityContext,
    *,
    run_id: Any,
    tenant_id: Any,
) -> list[str]:
    """Load the run's compiled definition and insert any newly-ready tasks.

    This is the wiring required by N2_native_dag_progression: until this
    runs, multi-step workflows would stall after the root task.
    """
    sql = """
    SELECT d.definition_yaml
    FROM workflow.biz_workflow_run r
    JOIN workflow.biz_workflow_definition d ON d.workflow_id = r.workflow_id
    WHERE r.run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, run_id)
    if not row:
        return []
    compiled = compile_workflow(row["definition_yaml"])
    return await materialize_next_tasks(
        pool,
        ctx,
        run_id,
        tenant_id,
        compiled,
    )


async def _update_run_status(pool: Any, ctx: SecurityContext, run_id: Any, tenant_id: Any) -> None:
    """Check if run status should transition based on all task statuses."""
    sql_tasks = """
    SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id = $1
    """
    sql_run = """
    SELECT status, slug FROM workflow.biz_workflow_run WHERE run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        task_rows = await conn.fetch(sql_tasks, run_id)
        run_row = await conn.fetchrow(sql_run, run_id)

    if not run_row:
        return

    task_statuses = {r["node_key"]: TaskStatus(r["status"]) for r in task_rows}
    current_status = WorkflowRunStatus(run_row["status"])
    new_status = transition_run_status(current_status, task_statuses)

    if new_status != current_status:
        now = datetime.now(UTC)
        sql_update = """
        UPDATE workflow.biz_workflow_run SET status = $2, ended_at = $3 WHERE run_id = $1
        """
        ended_at = now if new_status in TERMINAL_RUN_STATUSES else None
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(sql_update, run_id, str(new_status), ended_at)

        await emit_run_event(
            pool,
            ctx,
            tenant_id=tenant_id,
            run_id=run_id,
            event_type="RUN_STATUS_CHANGED",
            from_status=str(current_status),
            to_status=str(new_status),
        )

        if new_status == WorkflowRunStatus.COMPLETED:
            await notify_run_completed(
                pool, ctx, tenant_id=tenant_id, run_id=run_id, slug=run_row["slug"]
            )
        elif new_status == WorkflowRunStatus.FAILED:
            await notify_run_failed(
                pool, ctx, tenant_id=tenant_id, run_id=run_id, slug=run_row["slug"]
            )
