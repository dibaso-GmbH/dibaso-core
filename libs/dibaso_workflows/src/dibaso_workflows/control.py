"""Workflow control-plane operations shared by every caller surface.

The HTTP API (``core_api.workflow_api``) and the MCP server
(``mcp_server.main``) both expose "start run", "approve task" and
"rewind run". Before this module existed the MCP server carried its own
copies of that SQL, and they drifted: the MCP ``approve_task`` skipped the
segregation-of-duties check, never recorded the decision in ``output_json``
(so downstream gateways could not read it) and never resumed the run.

Every surface now calls the functions below, so invariants are enforced in
exactly one place. Surface-specific policy (e.g. the MCP opt-in gate for
task approval, see ``docs/architecture/mcp_task_approval_gate.md``) stays in
the surface; the shared invariants live here.

This is boundary code (DB + clock allowed). It is NOT part of the
deterministic zone scanned by ``_sandbox_check``.
"""

from __future__ import annotations

import contextlib
import json
import uuid
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import (
    TERMINAL_RUN_STATUSES,
    TaskStatus,
    WorkflowRunStatus,
    sql_status_list,
)
from dibaso_workflows.launcher import StartedRun, start_workflow_run
from dibaso_workflows.notifications import add_task_comment, create_run_thread
from dibaso_workflows.runtime import transition_run_status
from dibaso_workflows.scheduler import emit_run_event, materialize_next_tasks

_ALREADY_TERMINATED_TASK_STATUSES_SQL = sql_status_list({TaskStatus.CANCELED, TaskStatus.ABORTED})


def actor_of(ctx: SecurityContext) -> str:
    """Canonical actor string recorded on events and decisions."""
    return str(ctx.principal_id or ctx.subject)


# ── Run status / resume ─────────────────────────────────────────────────────


async def recompute_run_status(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> None:
    """Transition the run status from the current task statuses + emit an event."""
    sql_tasks = "SELECT node_key, status FROM workflow.biz_task_instance WHERE run_id = $1"
    sql_run = "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1"
    async with rls_connection(pool, ctx) as conn:
        task_rows = await conn.fetch(sql_tasks, run_id)
        run_row = await conn.fetchrow(sql_run, run_id)
    if not run_row:
        return
    task_statuses = {r["node_key"]: TaskStatus(r["status"]) for r in task_rows}
    current_status = WorkflowRunStatus(run_row["status"])
    new_status = transition_run_status(current_status, task_statuses)
    if new_status == current_status:
        return
    now = datetime.now(UTC)
    ended_at = now if new_status in TERMINAL_RUN_STATUSES else None
    sql_update = "UPDATE workflow.biz_workflow_run SET status = $2, ended_at = $3 WHERE run_id = $1"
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


async def resume_run(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> None:
    """Resume a run after a human/API task transition: materialize newly-ready
    downstream tasks (gateway-aware) and recompute the run status immediately,
    instead of waiting for the next worker poll (FIT-GAP-04)."""
    sql = """
    SELECT d.definition_yaml
    FROM workflow.biz_workflow_run r
    JOIN workflow.biz_workflow_definition d ON d.workflow_id = r.workflow_id
    WHERE r.run_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, run_id)
    if not row:
        return
    compiled = compile_workflow(row["definition_yaml"])
    await materialize_next_tasks(pool, ctx, run_id, tenant_id, compiled)
    await recompute_run_status(pool, ctx, run_id, tenant_id)


# ── Start ───────────────────────────────────────────────────────────────────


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
    """Start a run via the shared launcher and attach a collab thread.

    Returns ``(started_run, collab_thread_id)``. An idempotent replay
    (``started_run.reused``) returns the existing run and does not create a
    second thread. Thread creation is best-effort, as in the HTTP API.
    Raises ``WF_DEFINITION_NOT_FOUND`` when no enabled definition exists.
    """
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

    thread_id: uuid.UUID | None = None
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
        thread_id = None  # Non-fatal: run proceeds without collab thread
    return started, thread_id


# ── Approve ─────────────────────────────────────────────────────────────────


async def enforce_distinct_approver(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    approver: str,
) -> None:
    """Segregation-of-duties guard. If the run carries
    ``require_distinct_approver: true`` in its input, the approving principal
    must differ from the run's author (``input_json.requested_by`` or the run
    ``created_by``). Raises WF_APPROVAL_SELF_APPROVAL_FORBIDDEN otherwise."""
    sql = """
    SELECT r.input_json, r.created_by
    FROM workflow.biz_task_instance t
    JOIN workflow.biz_workflow_run r ON r.run_id = t.run_id
    WHERE t.task_id = $1
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, task_id)
    if not row:
        return
    run_input = row["input_json"]
    if isinstance(run_input, str):
        run_input = json.loads(run_input)
    run_input = run_input or {}
    if not run_input.get("require_distinct_approver"):
        return
    author = str(run_input.get("requested_by") or row["created_by"] or "")
    if author and author == approver:
        raise AppError(
            "WF_APPROVAL_SELF_APPROVAL_FORBIDDEN",
            meta={"approver": approver},
        )


async def approve_task(
    pool: Any,
    ctx: SecurityContext,
    task_id: uuid.UUID,
    *,
    reason: str | None = None,
    evidence_ref: str | None = None,
    channel: str | None = None,
) -> dict[str, Any]:
    """Approve a task in ``WAITING_APPROVAL`` and resume the run.

    Enforces segregation of duties, records the decision in the task's
    ``output_json`` (read by downstream gateways, e.g.
    ``approve.decision == 'approved'``), appends ``TASK_APPROVED``, comments on
    the run thread, and materializes the next tasks.

    ``channel`` (e.g. ``"mcp"``) is recorded on the decision and the event so
    the audit trail shows which surface the approval came through. It is
    omitted when ``None`` to keep the HTTP API's records unchanged.

    Raises ``WF_APPROVAL_SELF_APPROVAL_FORBIDDEN`` or ``WF_TASK_NOT_FOUND``.
    """
    now = datetime.now(UTC)
    actor = actor_of(ctx)

    await enforce_distinct_approver(pool, ctx, task_id, actor)

    decision_output: dict[str, Any] = {
        "decision": "approved",
        "reason": reason,
        "evidence_ref": evidence_ref,
        "decided_by": actor,
        "decided_at": now.isoformat(),
    }
    event_data: dict[str, Any] = {"reason": reason, "evidence_ref": evidence_ref}
    if channel is not None:
        decision_output["channel"] = channel
        event_data["channel"] = channel

    sql = f"""
    UPDATE workflow.biz_task_instance
    SET status = '{TaskStatus.APPROVED.value}', ended_at = $2, output_json = $3
    WHERE task_id = $1 AND status = '{TaskStatus.WAITING_APPROVAL.value}'
    RETURNING run_id, node_key, tenant_id, collab_thread_id
    """  # noqa: S608 -- only TaskStatus/WorkflowRunStatus enum constants are inlined; values are bind parameters
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(sql, task_id, now, json.dumps(decision_output))
    if not row:
        raise AppError("WF_TASK_NOT_FOUND", meta={"state": TaskStatus.WAITING_APPROVAL.value})

    await emit_run_event(
        pool,
        ctx,
        tenant_id=row["tenant_id"],
        run_id=row["run_id"],
        task_id=task_id,
        event_type="TASK_APPROVED",
        from_status=TaskStatus.WAITING_APPROVAL.value,
        to_status=TaskStatus.APPROVED.value,
        actor=actor,
        data_json=event_data,
    )

    if row["collab_thread_id"]:
        with contextlib.suppress(Exception):  # thread comment is best-effort
            await add_task_comment(
                pool,
                ctx,
                thread_id=row["collab_thread_id"],
                task_id=task_id,
                node_key=row["node_key"],
                status=TaskStatus.APPROVED.value,
            )

    # Resume the DAG immediately (gateway-aware) after the human decision.
    await resume_run(pool, ctx, row["run_id"], row["tenant_id"])

    return {"task_id": str(task_id), "status": TaskStatus.APPROVED.value}


# ── Rewind ──────────────────────────────────────────────────────────────────


async def rewind_run(
    pool: Any,
    ctx: SecurityContext,
    run_id: uuid.UUID,
    *,
    from_node_key: str,
    mode: str = "reset_downstream",
    reason: str | None = None,
) -> dict[str, Any]:
    """Bump ``run_revision``, cancel the node's live task and requeue it.

    The requeued task is inserted as a NEW iteration of the node
    (``max(iteration) + 1``). The scheduler treats the highest iteration as
    the node's current instance, so the fresh ``QUEUED`` task drives
    readiness while the canceled one stays in history. (Re-inserting at the
    default ``iteration = 0`` collided with ``uq_biz_task_instance_node_iteration``
    whenever the node had already been materialized, i.e. every real rewind.)

    Bump, cancel and requeue run in one transaction. History is never
    rewritten: a ``RUN_REWOUND`` event is appended.
    Raises ``WF_RUN_NOT_FOUND``.
    """
    now = datetime.now(UTC)
    actor = actor_of(ctx)

    sql_bump = f"""
    UPDATE workflow.biz_workflow_run
    SET run_revision = run_revision + 1, status = '{WorkflowRunStatus.RUNNING.value}'
    WHERE run_id = $1
    RETURNING run_revision, workflow_id, slug, version
    """  # noqa: S608 -- only TaskStatus/WorkflowRunStatus enum constants are inlined; values are bind parameters
    sql_reset = f"""
    UPDATE workflow.biz_task_instance
    SET status = '{TaskStatus.CANCELED.value}', ended_at = $3
    WHERE run_id = $1 AND node_key = $2
      AND status NOT IN {_ALREADY_TERMINATED_TASK_STATUSES_SQL}
    """  # noqa: S608 -- only TaskStatus/WorkflowRunStatus enum constants are inlined; values are bind parameters
    sql_requeue = f"""
    INSERT INTO workflow.biz_task_instance
        (tenant_id, run_id, node_key, iteration, status, actor_kind, created_by)
    SELECT $1, $2, $3, COALESCE(MAX(iteration), -1) + 1,
           '{TaskStatus.QUEUED.value}', 'SYSTEM', $4
    FROM workflow.biz_task_instance
    WHERE run_id = $2 AND node_key = $3
    """  # noqa: S608 -- only TaskStatus/WorkflowRunStatus enum constants are inlined; values are bind parameters
    async with rls_connection(pool, ctx) as conn:
        run_row = await conn.fetchrow(sql_bump, run_id)
        if not run_row:
            raise AppError("WF_RUN_NOT_FOUND")
        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- SQL built from enum constants only; values are bind parameters
        await conn.execute(sql_reset, run_id, from_node_key, now)
        # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- SQL built from enum constants only; values are bind parameters
        await conn.execute(sql_requeue, ctx.tenant_id, run_id, from_node_key, actor)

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
            "new_revision": run_row["run_revision"],
        },
    )

    return {
        "run_id": str(run_id),
        "run_revision": run_row["run_revision"],
        "from_node_key": from_node_key,
    }


__all__ = [
    "actor_of",
    "approve_task",
    "enforce_distinct_approver",
    "recompute_run_status",
    "resume_run",
    "rewind_run",
    "start_run",
]
