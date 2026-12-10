"""Workflow control plane shared by the HTTP API and the MCP server: start, decide, resume and rewind runs.

Every surface calls these functions so invariants (segregation of duties, recorded decisions, run
resumption) hold in one place; surface policy such as the MCP approval opt-in stays in the surface.
Boundary code (DB and clock allowed), outside the deterministic zone.
"""

import contextlib
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import record_hitl_decision
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import TERMINAL_RUN_STATUSES, TaskStatus, WorkflowRunStatus
from dibaso_workflows.launcher import StartedRun, start_workflow_run
from dibaso_workflows.notifications import add_task_comment, create_run_thread
from dibaso_workflows.runtime import transition_run_status
from dibaso_workflows.scheduler import emit_run_event, materialize_next_tasks


def actor_of(ctx: SecurityContext) -> str:
    return str(ctx.principal_id or ctx.subject)


async def recompute_run_status(
    pool: Any, ctx: SecurityContext, run_id: uuid.UUID, tenant_id: uuid.UUID
) -> WorkflowRunStatus | None:
    """Apply the run status implied by its tasks and emit RUN_STATUS_CHANGED; the new status if it changed."""
    async with rls_connection(pool, ctx) as conn:
        task_rows = await conn.fetch(
            "SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id = $1", run_id
        )
        current = await conn.fetchval(
            "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1", run_id
        )
    if current is None:
        return None
    current = WorkflowRunStatus(current)
    new_status = transition_run_status(
        current, {r["node_key"]: TaskStatus(r["status"]) for r in task_rows}
    )
    if new_status == current:
        return None
    ended_at = datetime.now(UTC) if new_status in TERMINAL_RUN_STATUSES else None
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE workflow.biz_workflow_run SET status = $2, ended_at = $3 WHERE run_id = $1",
            run_id,
            str(new_status),
            ended_at,
        )
    await emit_run_event(
        pool,
        ctx,
        tenant_id=tenant_id,
        run_id=run_id,
        event_type="RUN_STATUS_CHANGED",
        from_status=str(current),
        to_status=str(new_status),
    )
    return new_status


async def materialize_run(
    pool: Any, ctx: SecurityContext, run_id: uuid.UUID, tenant_id: uuid.UUID
) -> None:
    """Queue the run's newly ready tasks under its stored definition."""
    sql = """
    SELECT d.definition_yaml
    FROM workflow.biz_workflow_run r
    JOIN workflow.biz_workflow_definition d ON d.workflow_id = r.workflow_id
    WHERE r.run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        definition_yaml = await conn.fetchval(sql, run_id)
    if definition_yaml is not None:
        compiled = compile_workflow(definition_yaml)
        await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)


async def resume_run(
    pool: Any, ctx: SecurityContext, run_id: uuid.UUID, tenant_id: uuid.UUID
) -> None:
    """Advance a run right after a human or API task transition instead of waiting for the worker."""
    await materialize_run(pool, ctx, run_id, tenant_id)
    await recompute_run_status(pool, ctx, run_id, tenant_id)


async def start_run(
    pool: Any,
    ctx: SecurityContext,
    *,
    slug: str,
    input_json: dict[str, Any] | None = None,
    trigger_kind: str = "API",
    idempotency_key: str | None = None,
    primary_resource_urn: str | None = None,
) -> tuple[StartedRun, uuid.UUID | None]:
    """Start a run and attach a best-effort collab thread; an idempotent replay returns the existing thread."""
    started = await start_workflow_run(
        pool,
        ctx,
        slug=slug,
        input_json=input_json,
        trigger_kind=trigger_kind,
        idempotency_key=idempotency_key,
        primary_resource_urn=primary_resource_urn,
    )
    if started.reused:
        async with rls_connection(pool, ctx) as conn:
            thread_id = await conn.fetchval(
                "SELECT collab_thread_id FROM workflow.biz_workflow_run WHERE run_id = $1",
                started.run_id,
            )
        return started, thread_id

    try:
        thread_id = await create_run_thread(
            pool,
            ctx,
            tenant_id=ctx.tenant_id,
            run_id=started.run_id,
            slug=slug,
            resource_urn=primary_resource_urn,
        )
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(
                "UPDATE workflow.biz_workflow_run SET collab_thread_id = $2 WHERE run_id = $1",
                started.run_id,
                thread_id,
            )
    except Exception:
        thread_id = None
    return started, thread_id


async def enforce_approver(
    pool: Any, ctx: SecurityContext, task_id: uuid.UUID, approver: str
) -> None:
    """Run input ``require_distinct_approver``: the approver is not the run's author; ``require_assignee_role``: the approver holds the role the task is assigned to."""
    sql = """
    SELECT r.input_json, r.created_by, t.assignee_ref
    FROM workflow.biz_task_instance t
    JOIN workflow.biz_workflow_run r ON r.run_id = t.run_id
    WHERE t.task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, task_id)
    if not row:
        return
    run_input = row["input_json"]
    run_input = (json.loads(run_input) if isinstance(run_input, str) else run_input) or {}
    if run_input.get("require_assignee_role") and not ctx.has_any_role(row["assignee_ref"]):
        raise AppError("WF_APPROVAL_ROLE_REQUIRED", meta={"role": row["assignee_ref"]})
    if not run_input.get("require_distinct_approver"):
        return
    author = str(run_input.get("requested_by") or row["created_by"] or "")
    if author and author == approver:
        raise AppError("WF_APPROVAL_SELF_APPROVAL_FORBIDDEN", meta={"approver": approver})


async def _decide(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    status: TaskStatus,
    *,
    reason: str | None,
    evidence_ref: str | None,
    channel: str | None = None,
) -> dict[str, Any]:
    now = datetime.now(UTC)
    actor = actor_of(ctx)
    decision = {
        "decision": status.lower(),
        "reason": reason,
        "evidence_ref": evidence_ref,
        "decided_by": actor,
        "decided_at": now.isoformat(),
    }
    event_data: dict[str, Any] = {"reason": reason, "evidence_ref": evidence_ref}
    if channel is not None:
        decision["channel"] = event_data["channel"] = channel

    sql = """
    UPDATE workflow.biz_task_instance
    SET status = $4, ended_at = $2, output_json = $3
    WHERE task_id = $1 AND status = $5
    RETURNING run_id, node_key, tenant_id, collab_thread_id, created_at
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql, task_id, now, json.dumps(decision), status, TaskStatus.WAITING_APPROVAL
        )
    if not row:
        raise AppError("WF_TASK_NOT_FOUND", meta={"state": TaskStatus.WAITING_APPROVAL.value})
    record_hitl_decision(
        service="dibaso-workflows",
        kind="workflow_task",
        decision=decision["decision"],
        duration_seconds=(now - row["created_at"]).total_seconds(),
    )

    await emit_run_event(
        pool,
        ctx,
        tenant_id=row["tenant_id"],
        run_id=row["run_id"],
        task_id=task_id,
        event_type=f"TASK_{status}",
        from_status=TaskStatus.WAITING_APPROVAL.value,
        to_status=status.value,
        actor=actor,
        data_json=event_data,
    )
    if row["collab_thread_id"]:
        with contextlib.suppress(Exception):
            await add_task_comment(
                pool,
                ctx,
                thread_id=row["collab_thread_id"],
                task_id=task_id,
                node_key=row["node_key"],
                status=status.value,
            )
    await resume_run(pool, ctx, row["run_id"], row["tenant_id"])
    return {"task_id": str(task_id), "status": status.value}


async def approve_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    *,
    reason: str | None = None,
    evidence_ref: str | None = None,
    channel: str | None = None,
) -> dict[str, Any]:
    """Approve a WAITING_APPROVAL task under segregation of duties, record the decision and resume the run.

    The decision lands in the task's ``output_json`` for gateways; ``channel`` (e.g. ``"mcp"``) is
    recorded on the decision and event when given.
    """
    await enforce_approver(pool, ctx, task_id, actor_of(ctx))
    return await _decide(
        pool,
        ctx,
        task_id,
        TaskStatus.APPROVED,
        reason=reason,
        evidence_ref=evidence_ref,
        channel=channel,
    )


async def reject_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    *,
    reason: str | None = None,
    evidence_ref: str | None = None,
) -> dict[str, Any]:
    """Reject a WAITING_APPROVAL task, record the decision and resume the run onto its reject branch."""
    return await _decide(
        pool, ctx, task_id, TaskStatus.REJECTED, reason=reason, evidence_ref=evidence_ref
    )


async def submit_task(
    pool: Any, ctx: SecurityContext, task_id: uuid.UUID, output_json: dict[str, Any]
) -> dict[str, Any]:
    """Complete a WAITING_INPUT form task under segregation of duties and resume the run; the output records ``decided_by`` and ``decided_at``."""
    actor = actor_of(ctx)
    await enforce_approver(pool, ctx, task_id, actor)
    now = datetime.now(UTC)
    output = {**output_json, "decided_by": actor, "decided_at": now.isoformat()}
    sql = """
    UPDATE workflow.biz_task_instance
    SET status = $4, ended_at = $2, output_json = $3
    WHERE task_id = $1 AND status = $5
    RETURNING run_id, tenant_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql, task_id, now, json.dumps(output), TaskStatus.COMPLETED, TaskStatus.WAITING_INPUT
        )
    if not row:
        raise AppError("WF_TASK_NOT_FOUND", meta={"state": TaskStatus.WAITING_INPUT.value})
    await emit_run_event(
        pool,
        ctx,
        tenant_id=row["tenant_id"],
        run_id=row["run_id"],
        task_id=task_id,
        event_type="TASK_SUBMITTED",
        from_status=TaskStatus.WAITING_INPUT.value,
        to_status=TaskStatus.COMPLETED.value,
        actor=actor,
    )
    await resume_run(pool, ctx, row["run_id"], row["tenant_id"])
    return {"task_id": str(task_id), "status": TaskStatus.COMPLETED.value}


async def rewind_run(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    *,
    from_node_key: str,
    mode: str = "reset_downstream",
    reason: str | None = None,
) -> dict[str, Any]:
    """Bump ``run_revision``, cancel the node's live task and requeue it as its next iteration, in one transaction.

    History is appended to (RUN_REWOUND), never rewritten. Raises WF_RUN_NOT_FOUND.
    """
    now = datetime.now(UTC)
    actor = actor_of(ctx)
    sql_bump = """
    UPDATE workflow.biz_workflow_run
    SET run_revision = run_revision + 1, status = $2
    WHERE run_id = $1
    RETURNING run_revision
    """
    sql_reset = """
    UPDATE workflow.biz_task_instance
    SET status = $4, ended_at = $3
    WHERE run_id = $1 AND node_key = $2
      AND status <> ALL($5::text[])
    """
    sql_requeue = """
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, iteration, status, actor_kind, created_by)
    SELECT $1, $2, $3, COALESCE(MAX(iteration), -1) + 1,
           $5, 'SYSTEM', $4
    FROM workflow.biz_task_instance
    WHERE run_id = $2 AND node_key = $3
    """
    async with rls_connection(pool, ctx) as conn:
        revision = await conn.fetchval(sql_bump, run_id, WorkflowRunStatus.RUNNING)
        if revision is None:
            raise AppError("WF_RUN_NOT_FOUND")
        await conn.execute(
            sql_reset,
            run_id,
            from_node_key,
            now,
            TaskStatus.CANCELED,
            [TaskStatus.CANCELED, TaskStatus.ABORTED],
        )
        await conn.execute(
            sql_requeue, ctx.tenant_id, run_id, from_node_key, actor, TaskStatus.QUEUED
        )

    await emit_run_event(
        pool,
        ctx,
        tenant_id=ctx.tenant_id,
        run_id=run_id,
        event_type="RUN_REWOUND",
        actor=actor,
        data_json={
            "from_node_key": from_node_key,
            "mode": mode,
            "reason": reason,
            "new_revision": revision,
        },
    )
    return {"run_id": str(run_id), "run_revision": revision, "from_node_key": from_node_key}
