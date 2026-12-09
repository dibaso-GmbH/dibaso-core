"""Workflow loops of the job worker.

- workflow_trigger_loop: starts runs of definitions with an ``interval_seconds`` schedule
- workflow_ready_task_loop: claims one task at a time and runs its executor under a heartbeat
- workflow_timeout_sweeper_loop: marks timed-out tasks, fails or retries tasks whose heartbeat stopped
"""

import asyncio
import json
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call, start_named_span
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_setting
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import WorkflowRunStatus
from dibaso_workflows.control import materialize_run, recompute_run_status
from dibaso_workflows.executors import get_executor
from dibaso_workflows.notifications import (
    notify_run_completed,
    notify_run_failed,
    notify_task_timed_out,
    notify_task_waiting,
)
from dibaso_workflows.scheduler import (
    claim_ready_tasks,
    complete_task,
    emit_run_event,
    fail_task,
    heartbeat_task_attempt,
    start_task_attempt,
    sweep_stuck_heartbeats,
    timeout_tasks,
)

log = logging.getLogger(__name__)
_SPAN = {"service.name": "job-worker"}
_RUN_NOTIFICATIONS = {
    WorkflowRunStatus.COMPLETED: notify_run_completed,
    WorkflowRunStatus.FAILED: notify_run_failed,
}


def _ctx(tenant_id: uuid.UUID | None, subject: str = "worker") -> SecurityContext:
    return SecurityContext(
        subject=subject,
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )


_WORKER_CTX = _ctx(None)


@log_call("workflow_trigger_loop")
async def workflow_trigger_loop(pool: Any) -> None:
    interval = float(get_setting("DIBASO_WF_TRIGGER_SECONDS", "5"))
    sql_defs = """
    SELECT workflow_id, tenant_id, slug, version, schedule_json, definition_yaml
    FROM workflow.biz_workflow_definition
    WHERE enabled = true AND schedule_json IS NOT NULL
    """
    sql_exists = """
    SELECT 1 FROM workflow.biz_workflow_run
    WHERE workflow_id = $1 AND idempotency_key = $2
    """
    sql_run = """
    INSERT INTO workflow.biz_workflow_run
        (tenant_id, workflow_id, slug, version, status, started_at,
         trigger_kind, idempotency_key, created_by)
    VALUES ($1, $2, $3, $4, 'QUEUED', $5, 'INTERVAL', $6, 'scheduler')
    RETURNING run_id
    """
    sql_task = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, status, actor_kind, created_by)
    VALUES ($1, $2, $3, 'QUEUED', $4, 'scheduler')
    """
    while True:
        try:
            with start_named_span("worker.wf_trigger", attributes=_SPAN):
                async with rls_connection(pool, _WORKER_CTX) as conn:
                    rows = await conn.fetch(sql_defs)
                now = datetime.now(UTC)
                for row in rows:
                    schedule = row["schedule_json"]
                    schedule = json.loads(schedule) if isinstance(schedule, str) else schedule
                    if not schedule or not (interval_secs := schedule.get("interval_seconds")):
                        continue
                    idem_key = (
                        f"interval:{row['workflow_id']}:{int(now.timestamp()) // interval_secs}"
                    )
                    async with rls_connection(pool, _WORKER_CTX) as conn:
                        if await conn.fetchrow(sql_exists, row["workflow_id"], idem_key):
                            continue
                    ctx = _ctx(row["tenant_id"], "scheduler")
                    compiled = compile_workflow(row["definition_yaml"])
                    root_node = compiled.nodes[compiled.start_node_key]
                    async with rls_connection(pool, ctx) as conn:
                        run_id = await conn.fetchval(
                            sql_run,
                            row["tenant_id"],
                            row["workflow_id"],
                            row["slug"],
                            row["version"],
                            now,
                            idem_key,
                        )
                    async with rls_connection(pool, ctx) as conn:
                        await conn.execute(
                            sql_task,
                            row["tenant_id"],
                            run_id,
                            compiled.start_node_key,
                            getattr(root_node, "actor_kind", "SYSTEM"),
                        )
                    log.info(
                        "wf_interval_trigger",
                        extra={
                            "event": "wf_interval_trigger",
                            "workflow_id": str(row["workflow_id"]),
                            "run_id": str(run_id),
                        },
                    )
        except Exception:
            log.exception("wf_trigger_loop_failed", extra={"event": "wf_trigger_loop_failed"})
        await asyncio.sleep(interval)


@log_call("workflow_ready_task_loop")
async def workflow_ready_task_loop(pool: Any) -> None:
    interval = float(get_setting("DIBASO_WF_TASK_SECONDS", "1"))
    beat_interval = float(get_setting("DIBASO_WF_HEARTBEAT_SECONDS", "30"))
    while True:
        try:
            with start_named_span("worker.wf_ready_tasks", attributes=_SPAN):
                while claimed := await claim_ready_tasks(pool, _WORKER_CTX, limit=1):
                    await _run_task(pool, claimed[0], beat_interval)
        except Exception:
            log.exception("wf_task_loop_failed", extra={"event": "wf_task_loop_failed"})
        await asyncio.sleep(interval)


async def _run_task(pool: Any, task: dict, beat_interval: float) -> None:
    tenant_id, run_id, task_id = task["tenant_id"], task["run_id"], task["task_id"]
    ctx = _ctx(tenant_id)
    attempt = await start_task_attempt(
        pool, ctx, task_id=task_id, tenant_id=tenant_id, executor_id="job-worker"
    )
    try:
        beat = asyncio.create_task(_heartbeat(pool, ctx, attempt["attempt_id"], beat_interval))
        try:
            result = await get_executor(_get_task_kind(task)).execute(
                task=task, run={}, context={}, pool=pool, ctx=ctx
            )
        finally:
            beat.cancel()

        if result.waiting_status:
            sql_wait = """
            UPDATE workflow.biz_task_instance
            SET status = $2, output_json = COALESCE($3, output_json)
            WHERE task_id = $1
            """
            output = None if result.output_json is None else json.dumps(result.output_json)
            async with rls_connection(pool, ctx) as conn:
                await conn.execute(sql_wait, task_id, result.waiting_status, output)
            await emit_run_event(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                task_id=task_id,
                event_type=f"TASK_{result.waiting_status}",
                from_status="RUNNING",
                to_status=result.waiting_status,
            )
            await notify_task_waiting(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                task_id=task_id,
                node_key=task["node_key"],
                status=result.waiting_status,
                assignee_ref=task.get("assignee_ref"),
            )
        else:
            await complete_task(pool, ctx, task_id, result.output_json)
            await emit_run_event(
                pool,
                ctx,
                tenant_id=tenant_id,
                run_id=run_id,
                task_id=task_id,
                event_type="TASK_COMPLETED",
                from_status="RUNNING",
                to_status="COMPLETED",
                node_key=task["node_key"],
                attempt_no=attempt["attempt_no"],
            )
            await materialize_run(pool, ctx, run_id, tenant_id)
    except NotImplementedError:
        await fail_task(pool, ctx, task_id, "Not implemented", {"error": "stub_executor"})
    except Exception as e:
        new_status = await fail_task(pool, ctx, task_id, str(e))
        await emit_run_event(
            pool,
            ctx,
            tenant_id=tenant_id,
            run_id=run_id,
            task_id=task_id,
            event_type="TASK_FAILED",
            from_status="RUNNING",
            to_status=str(new_status),
        )
    await _update_run_status(pool, ctx, run_id, tenant_id)


async def _heartbeat(pool: Any, ctx: SecurityContext, attempt_id: Any, interval: float) -> None:
    while True:
        await asyncio.sleep(interval)
        await heartbeat_task_attempt(pool, ctx, attempt_id)


@log_call("workflow_timeout_sweeper_loop")
async def workflow_timeout_sweeper_loop(pool: Any) -> None:
    interval = float(get_setting("DIBASO_WF_TIMEOUT_SECONDS", "5"))
    sql_task = """
    SELECT run_id, node_key, tenant_id
    FROM workflow.biz_task_instance WHERE task_id = $1
    """
    while True:
        try:
            with start_named_span("worker.wf_timeout", attributes=_SPAN):
                timed_out = await timeout_tasks(pool, _WORKER_CTX)
                for task_id in timed_out:
                    async with rls_connection(pool, _WORKER_CTX) as conn:
                        row = await conn.fetchrow(sql_task, task_id)
                    if not row:
                        continue
                    ctx = _ctx(row["tenant_id"])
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
                    ctx = _ctx(row["tenant_id"])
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
                        extra={"event": "wf_timeout_sweep", "timed_out_count": len(timed_out)},
                    )
        except Exception:
            log.exception("wf_timeout_loop_failed", extra={"event": "wf_timeout_loop_failed"})
        await asyncio.sleep(interval)


def _get_task_kind(task: dict) -> str:
    input_json = task.get("input_json") or {}
    if isinstance(input_json, str):
        input_json = json.loads(input_json)
    return input_json.get("task_kind", "system_step")


async def _update_run_status(
    pool: Any, ctx: SecurityContext, run_id: uuid.UUID, tenant_id: uuid.UUID
) -> None:
    """Recompute the run status and notify when the run completed or failed."""
    notify = _RUN_NOTIFICATIONS.get(await recompute_run_status(pool, ctx, run_id, tenant_id))
    if notify:
        async with rls_connection(pool, ctx) as conn:
            slug = await conn.fetchval(
                "SELECT slug FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
            )
        await notify(pool, ctx, tenant_id=tenant_id, run_id=run_id, slug=slug)
