"""Workflow control plane API routes."""

from __future__ import annotations
from dibaso_common.observability import log_call

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any

import yaml
from fastapi import APIRouter, Depends, Query, Response

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import start_named_span
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.engine import build_task_input_envelope
from dibaso_workflows.contracts.api import (
    RunRewindRequest,
    TaskApproveRequest,
    TaskCallbackRequest,
    TaskInstanceResponse,
    TaskRejectRequest,
    TaskRetryRequest,
    TaskSubmitRequest,
    WorkflowDefinitionCreateRequest,
    WorkflowDefinitionResponse,
    WorkflowRunResponse,
    WorkflowRunStartRequest,
)
from dibaso_workflows.contracts.statuses import (
    ACTIVE_TASK_STATUSES,
    TERMINAL_RUN_STATUSES,
    TaskStatus,
    WorkflowRunStatus,
    sql_status_list,
)

# Pre-rendered SQL fragments — single source of truth in statuses.py.
_ACTIVE_TASK_STATUSES_SQL = sql_status_list(ACTIVE_TASK_STATUSES)
_ALREADY_TERMINATED_TASK_STATUSES_SQL = sql_status_list(
    {TaskStatus.CANCELED, TaskStatus.ABORTED}
)
_RETRIABLE_TASK_STATUSES_SQL = sql_status_list(
    {TaskStatus.FAILED, TaskStatus.TIMED_OUT}
)
from dibaso_workflows.notifications import add_task_comment, create_run_thread
from dibaso_workflows.scheduler import complete_task, emit_run_event
from dibaso_workflows.scheduler import materialize_next_tasks
from dibaso_workflows.runtime import transition_run_status

router = APIRouter(prefix="/v1", tags=["workflows"])  # allowed-prefix-dup: disjoint endpoints under shared base

_pool: Any = None


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


async def _require_pool() -> Any:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


async def _resume_run(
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
    await _recompute_run_status(pool, ctx, run_id, tenant_id)


async def _recompute_run_status(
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
    now = datetime.now(timezone.utc)
    ended_at = now if new_status in TERMINAL_RUN_STATUSES else None
    sql_update = "UPDATE workflow.biz_workflow_run SET status = $2, ended_at = $3 WHERE run_id = $1"
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql_update, run_id, str(new_status), ended_at)
    await emit_run_event(
        pool, ctx,
        tenant_id=tenant_id,
        run_id=run_id,
        event_type="RUN_STATUS_CHANGED",
        from_status=str(current_status),
        to_status=str(new_status),
    )


async def _enforce_distinct_approver(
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


# ── Definitions ──────────────────────────────────────────────────────────────

@router.get("/workflows", response_model=list[WorkflowDefinitionResponse])
@log_call("list_workflows")
async def list_workflows(
    slug: str | None = Query(None, description="Filter by workflow slug"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> list[WorkflowDefinitionResponse]:
    with start_named_span("workflow.list_definitions", attributes={"dibaso.entity": "workflow_definition"}):
        offset = (page - 1) * page_size
        if slug:
            sql = """
            SELECT workflow_id, slug, version, version_ordinal, enabled,
                   definition_hash, source_kind, schedule_json, created_at, created_by
            FROM workflow.biz_workflow_definition
            WHERE enabled = true AND slug = $1
            ORDER BY version_ordinal DESC
            LIMIT $2 OFFSET $3
            """
            async with rls_connection(pool, ctx) as conn:
                rows = await conn.fetch(sql, slug, page_size, offset)
        else:
            sql = """
            SELECT workflow_id, slug, version, version_ordinal, enabled,
                   definition_hash, source_kind, schedule_json, created_at, created_by
            FROM workflow.biz_workflow_definition
            WHERE enabled = true
            ORDER BY slug, version_ordinal DESC
            LIMIT $1 OFFSET $2
            """
            async with rls_connection(pool, ctx) as conn:
                rows = await conn.fetch(sql, page_size, offset)

    return [
        WorkflowDefinitionResponse(
            workflow_id=r["workflow_id"],
            slug=r["slug"],
            version=r["version"],
            version_ordinal=r["version_ordinal"],
            enabled=r["enabled"],
            definition_hash=r["definition_hash"],
            source_kind=r["source_kind"],
            schedule_json=r["schedule_json"],
            created_at=r["created_at"],
            created_by=r["created_by"],
        )
        for r in rows
    ]


@router.post("/workflows", response_model=WorkflowDefinitionResponse, status_code=201)
@log_call("create_workflow")
async def create_workflow(
    request: WorkflowDefinitionCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> WorkflowDefinitionResponse:
    with start_named_span("workflow.create_definition", attributes={"dibaso.entity": "workflow_definition"}):
        # Validate YAML via compiler
        try:
            compile_workflow(request.definition_yaml)
        except (AppError, yaml.YAMLError) as e:
            raise AppError("WF_INVALID_DEFINITION", meta={"detail": str(e)}) from e

        definition_hash = hashlib.sha256(request.definition_yaml.encode()).hexdigest()

        # Compute version_ordinal
        sql_ordinal = """
        SELECT COALESCE(MAX(version_ordinal), 0) + 1 AS next_ordinal
        FROM workflow.biz_workflow_definition
        WHERE slug = $1
        """
        sql_insert = """
        INSERT INTO workflow.biz_workflow_definition
            (tenant_id, slug, version, version_ordinal, enabled, schedule_json,
             definition_yaml, definition_hash, source_kind, source_ref, created_by)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
        RETURNING workflow_id, created_at
        """
        async with rls_connection(pool, ctx) as conn:
            ordinal_row = await conn.fetchrow(sql_ordinal, request.slug)
            next_ordinal = ordinal_row["next_ordinal"]

            try:
                row = await conn.fetchrow(
                    sql_insert,
                    ctx.tenant_id,
                    request.slug,
                    request.version,
                    next_ordinal,
                    request.enabled,
                    json.dumps(request.schedule_json) if request.schedule_json else None,
                    request.definition_yaml,
                    definition_hash,
                    request.source_kind,
                    request.source_ref,
                    str(ctx.principal_id or ctx.subject),
                )
            except Exception as e:
                if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                    raise AppError("WF_DEFINITION_CONFLICT") from e
                raise

    return WorkflowDefinitionResponse(
        workflow_id=row["workflow_id"],
        slug=request.slug,
        version=request.version,
        version_ordinal=next_ordinal,
        enabled=request.enabled,
        definition_hash=definition_hash,
        source_kind=request.source_kind,
        schedule_json=request.schedule_json,
        created_at=row["created_at"],
        created_by=str(ctx.principal_id or ctx.subject),
    )


# ── Runs ─────────────────────────────────────────────────────────────────────

@router.post("/workflows/{slug}/runs", response_model=WorkflowRunResponse, status_code=201)
@log_call("start_run")
async def start_run(
    slug: str,
    request: WorkflowRunStartRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> WorkflowRunResponse:
    with start_named_span("workflow.start_run", attributes={"dibaso.entity": "workflow_run"}):
        # Get latest enabled definition
        sql_def = """
        SELECT workflow_id, slug, version, definition_yaml
        FROM workflow.biz_workflow_definition
        WHERE slug = $1 AND enabled = true
        ORDER BY version_ordinal DESC LIMIT 1
        """
        async with rls_connection(pool, ctx) as conn:
            def_row = await conn.fetchrow(sql_def, slug)
        if not def_row:
            raise AppError("WF_DEFINITION_NOT_FOUND", meta={"slug": slug})

        # Check idempotency
        if request.idempotency_key:
            sql_existing = """
            SELECT run_id, workflow_id, slug, version, status, started_at, ended_at,
                   trigger_kind, collab_thread_id, primary_resource_urn, run_revision
            FROM workflow.biz_workflow_run
            WHERE workflow_id = $1 AND idempotency_key = $2
            """
            async with rls_connection(pool, ctx) as conn:
                existing = await conn.fetchrow(sql_existing, def_row["workflow_id"], request.idempotency_key)
            if existing:
                return WorkflowRunResponse(**dict(existing))

        # Compile to get root nodes
        compiled = compile_workflow(def_row["definition_yaml"])
        now = datetime.now(timezone.utc)
        created_by = str(ctx.principal_id or ctx.subject)

        # Create run
        sql_run = """
        INSERT INTO workflow.biz_workflow_run
            (tenant_id, workflow_id, slug, version, status, started_at,
             trigger_kind, input_json, idempotency_key, primary_resource_urn, created_by)
        VALUES ($1, $2, $3, $4, 'QUEUED', $5, $6, $7, $8, $9, $10)
        RETURNING run_id
        """
        async with rls_connection(pool, ctx) as conn:
            run_row = await conn.fetchrow(
                sql_run,
                ctx.tenant_id,
                def_row["workflow_id"],
                def_row["slug"],
                def_row["version"],
                now,
                request.trigger_kind,
                json.dumps(request.input_json) if request.input_json else None,
                request.idempotency_key,
                request.primary_resource_urn,
                created_by,
            )
        run_id = run_row["run_id"]

        # Create initial task instances for root nodes
        root_node = compiled.nodes[compiled.start_node_key]
        sql_task = """
        INSERT INTO workflow.biz_task_instance
            (tenant_id, run_id, node_key, status, actor_kind, assignee_kind,
             assignee_ref, input_json, created_by)
        VALUES ($1, $2, $3, 'QUEUED', $4, $5, $6, $7, $8)
        """
        actor_kind = getattr(root_node, "actor_kind", "SYSTEM")
        assignee_kind = getattr(root_node, "assignee_kind", None)
        assignee_ref = getattr(root_node, "assignee_ref", None)
        input_mapping = getattr(root_node, "input_mapping", None)
        task_kind = getattr(root_node, "task_kind", "system_step")

        # Canonical task-input envelope (FIT-GAP-03): the root task gets the same
        # {task_kind, mapping, run_input, upstream} shape as downstream tasks.
        root_input_json = build_task_input_envelope(
            task_kind=task_kind,
            mapping=dict(input_mapping) if input_mapping else {},
            run_input=request.input_json or {},
            upstream={},
        )

        async with rls_connection(pool, ctx) as conn:
            await conn.execute(
                sql_task,
                ctx.tenant_id,
                run_id,
                compiled.start_node_key,
                actor_kind,
                assignee_kind,
                assignee_ref,
                json.dumps(root_input_json),
                created_by,
            )

        # Create collab thread for the run
        thread_id = None
        try:
            thread_id = await create_run_thread(
                pool, ctx,
                tenant_id=ctx.tenant_id,
                run_id=run_id,
                slug=slug,
                resource_urn=request.primary_resource_urn,
            )
            # Update run with thread_id
            sql_thread = "UPDATE workflow.biz_workflow_run SET collab_thread_id = $2 WHERE run_id = $1"
            async with rls_connection(pool, ctx) as conn:
                await conn.execute(sql_thread, run_id, thread_id)
        except Exception:
            pass  # Non-fatal: run proceeds without collab thread

        # Emit run event
        await emit_run_event(
            pool, ctx,
            tenant_id=ctx.tenant_id,
            run_id=run_id,
            event_type="RUN_STARTED",
            to_status="QUEUED",
            actor=created_by,
        )

    return WorkflowRunResponse(
        run_id=run_id,
        workflow_id=def_row["workflow_id"],
        slug=def_row["slug"],
        version=def_row["version"],
        status="QUEUED",
        started_at=now,
        trigger_kind=request.trigger_kind,
        collab_thread_id=thread_id,
        primary_resource_urn=request.primary_resource_urn,
    )


@router.get("/workflow-runs/{run_id}", response_model=dict)
@log_call("get_run")
async def get_run(
    run_id: uuid.UUID,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.get_run", attributes={"dibaso.entity": "workflow_run"}):
        sql_run = """
        SELECT run_id, workflow_id, slug, version, status, started_at, ended_at,
               trigger_kind, collab_thread_id, primary_resource_urn, run_revision,
               input_json, context_json, output_json
        FROM workflow.biz_workflow_run WHERE run_id = $1
        """
        sql_tasks = """
        SELECT task_id, run_id, node_key, status, actor_kind, assignee_kind,
               assignee_ref, priority, attempt, started_at, ended_at
        FROM workflow.biz_task_instance WHERE run_id = $1
        ORDER BY created_at
        """
        sql_events = """
        SELECT event_id, event_type, from_status, to_status, actor, data_json, created_at
        FROM workflow.biz_run_event WHERE run_id = $1
        ORDER BY created_at DESC LIMIT 50
        """
        async with rls_connection(pool, ctx) as conn:
            run_row = await conn.fetchrow(sql_run, run_id)
            if not run_row:
                raise AppError("WF_RUN_NOT_FOUND")
            task_rows = await conn.fetch(sql_tasks, run_id)
            event_rows = await conn.fetch(sql_events, run_id)

    return {
        "run": dict(run_row),
        "tasks": [dict(r) for r in task_rows],
        "events": [dict(r) for r in event_rows],
    }


@router.post("/workflow-runs/{run_id}/cancel", status_code=200)
@log_call("cancel_run")
async def cancel_run(
    run_id: uuid.UUID,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.cancel_run", attributes={"dibaso.entity": "workflow_run"}):
        now = datetime.now(timezone.utc)
        actor = str(ctx.principal_id or ctx.subject)

        sql_cancel_tasks = f"""
        UPDATE workflow.biz_task_instance
        SET status = 'CANCELED', ended_at = $2
        WHERE run_id = $1 AND status IN {_ACTIVE_TASK_STATUSES_SQL}
        RETURNING task_id
        """
        sql_cancel_run = """
        UPDATE workflow.biz_workflow_run
        SET status = 'CANCELED', ended_at = $2
        WHERE run_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            canceled = await conn.fetch(sql_cancel_tasks, run_id, now)
            await conn.execute(sql_cancel_run, run_id, now)

        await emit_run_event(
            pool, ctx,
            tenant_id=ctx.tenant_id,
            run_id=run_id,
            event_type="RUN_CANCELED",
            to_status="CANCELED",
            actor=actor,
        )

    return {"run_id": str(run_id), "status": "CANCELED", "tasks_canceled": len(canceled)}


@router.post("/workflow-runs/{run_id}/rewind", status_code=200)
@log_call("rewind_run")
async def rewind_run(
    run_id: uuid.UUID,
    request: RunRewindRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.rewind_run", attributes={"dibaso.entity": "workflow_run"}):
        now = datetime.now(timezone.utc)
        actor = str(ctx.principal_id or ctx.subject)

        # Increment run_revision
        sql_bump = """
        UPDATE workflow.biz_workflow_run
        SET run_revision = run_revision + 1, status = 'RUNNING'
        WHERE run_id = $1
        RETURNING run_revision, workflow_id, slug, version
        """
        async with rls_connection(pool, ctx) as conn:
            run_row = await conn.fetchrow(sql_bump, run_id)
        if not run_row:
            raise AppError("WF_RUN_NOT_FOUND")

        # Reset downstream tasks from the given node
        sql_reset = f"""
        UPDATE workflow.biz_task_instance
        SET status = 'CANCELED', ended_at = $3
        WHERE run_id = $1 AND node_key = $2
          AND status NOT IN {_ALREADY_TERMINATED_TASK_STATUSES_SQL}
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(sql_reset, run_id, request.from_node_key, now)

        # Re-create task for the rewound node
        sql_requeue = """
        INSERT INTO workflow.biz_task_instance
            (tenant_id, run_id, node_key, status, actor_kind, created_by)
        VALUES ($1, $2, $3, 'QUEUED', 'SYSTEM', $4)
        """
        async with rls_connection(pool, ctx) as conn:
            await conn.execute(sql_requeue, ctx.tenant_id, run_id, request.from_node_key, actor)

        await emit_run_event(
            pool, ctx,
            tenant_id=ctx.tenant_id,
            run_id=run_id,
            event_type="RUN_REWOUND",
            actor=actor,
            data_json={
                "from_node_key": request.from_node_key,
                "mode": request.mode,
                "reason": request.reason,
                "new_revision": run_row["run_revision"],
            },
        )

    return {
        "run_id": str(run_id),
        "run_revision": run_row["run_revision"],
        "from_node_key": request.from_node_key,
    }


# ── Task actions ─────────────────────────────────────────────────────────────

@router.post("/workflow-tasks/{task_id}/approve", status_code=200)
@log_call("approve_task")
async def approve_task(
    task_id: uuid.UUID,
    request: TaskApproveRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.approve_task", attributes={"dibaso.entity": "workflow_task"}):
        now = datetime.now(timezone.utc)
        actor = str(ctx.principal_id or ctx.subject)

        await _enforce_distinct_approver(pool, ctx, task_id, actor)

        decision_output = {
            "decision": "approved",
            "reason": request.reason,
            "evidence_ref": request.evidence_ref,
            "decided_by": actor,
            "decided_at": now.isoformat(),
        }
        sql = """
        UPDATE workflow.biz_task_instance
        SET status = 'APPROVED', ended_at = $2, output_json = $3
        WHERE task_id = $1 AND status = 'WAITING_APPROVAL'
        RETURNING run_id, node_key, tenant_id, collab_thread_id
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql, task_id, now, json.dumps(decision_output))
        if not row:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": "WAITING_APPROVAL"})

        await emit_run_event(
            pool, ctx,
            tenant_id=row["tenant_id"],
            run_id=row["run_id"],
            task_id=task_id,
            event_type="TASK_APPROVED",
            from_status="WAITING_APPROVAL",
            to_status="APPROVED",
            actor=actor,
            data_json={"reason": request.reason, "evidence_ref": request.evidence_ref},
        )

        # Add comment to thread if available
        if row["collab_thread_id"]:
            try:
                await add_task_comment(
                    pool, ctx,
                    thread_id=row["collab_thread_id"],
                    task_id=task_id,
                    node_key=row["node_key"],
                    status="APPROVED",
                )
            except Exception:
                pass

        # Resume the DAG immediately (gateway-aware) after the human decision.
        await _resume_run(pool, ctx, row["run_id"], row["tenant_id"])

    return {"task_id": str(task_id), "status": "APPROVED"}


@router.post("/workflow-tasks/{task_id}/reject", status_code=200)
@log_call("reject_task")
async def reject_task(
    task_id: uuid.UUID,
    request: TaskRejectRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.reject_task", attributes={"dibaso.entity": "workflow_task"}):
        now = datetime.now(timezone.utc)
        actor = str(ctx.principal_id or ctx.subject)

        decision_output = {
            "decision": "rejected",
            "reason": request.reason,
            "evidence_ref": request.evidence_ref,
            "decided_by": actor,
            "decided_at": now.isoformat(),
        }
        sql = f"""
        UPDATE workflow.biz_task_instance
        SET status = '{TaskStatus.REJECTED.value}', ended_at = $2, output_json = $3
        WHERE task_id = $1 AND status = '{TaskStatus.WAITING_APPROVAL.value}'
        RETURNING run_id, node_key, tenant_id, collab_thread_id
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql, task_id, now, json.dumps(decision_output))
        if not row:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": "WAITING_APPROVAL"})

        await emit_run_event(
            pool, ctx,
            tenant_id=row["tenant_id"],
            run_id=row["run_id"],
            task_id=task_id,
            event_type="TASK_REJECTED",
            from_status=TaskStatus.WAITING_APPROVAL.value,
            to_status=TaskStatus.REJECTED.value,
            actor=actor,
            data_json={"reason": request.reason, "evidence_ref": request.evidence_ref},
        )

        if row["collab_thread_id"]:
            try:
                await add_task_comment(
                    pool, ctx,
                    thread_id=row["collab_thread_id"],
                    task_id=task_id,
                    node_key=row["node_key"],
                    status=TaskStatus.REJECTED.value,
                )
            except Exception:
                pass

        # Resume the DAG so any downstream quarantine/compensation branch runs.
        await _resume_run(pool, ctx, row["run_id"], row["tenant_id"])

    return {"task_id": str(task_id), "status": TaskStatus.REJECTED.value}


@router.post("/workflow-tasks/{task_id}/submit", status_code=200)
@log_call("submit_task")
async def submit_task(
    task_id: uuid.UUID,
    request: TaskSubmitRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.submit_task", attributes={"dibaso.entity": "workflow_task"}):
        now = datetime.now(timezone.utc)

        sql = """
        UPDATE workflow.biz_task_instance
        SET status = 'COMPLETED', ended_at = $2, output_json = $3
        WHERE task_id = $1 AND status = 'WAITING_INPUT'
        RETURNING run_id, node_key, tenant_id
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql, task_id, now, json.dumps(request.output_json))
        if not row:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": "WAITING_INPUT"})

        await emit_run_event(
            pool, ctx,
            tenant_id=row["tenant_id"],
            run_id=row["run_id"],
            task_id=task_id,
            event_type="TASK_SUBMITTED",
            from_status="WAITING_INPUT",
            to_status="COMPLETED",
            actor=str(ctx.principal_id or ctx.subject),
        )

        # Resume the DAG immediately after the human input is submitted.
        await _resume_run(pool, ctx, row["run_id"], row["tenant_id"])

    return {"task_id": str(task_id), "status": "COMPLETED"}


@router.post("/workflow-tasks/{task_id}/retry", status_code=200)
@log_call("retry_task")
async def retry_task(
    task_id: uuid.UUID,
    request: TaskRetryRequest | None = None,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.retry_task", attributes={"dibaso.entity": "workflow_task"}):
        sql = f"""
        UPDATE workflow.biz_task_instance
        SET status = 'QUEUED', retry_at = NULL
        WHERE task_id = $1 AND status IN {_RETRIABLE_TASK_STATUSES_SQL}
        RETURNING run_id, node_key, tenant_id
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql, task_id)
        if not row:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": "retriable"})

        await emit_run_event(
            pool, ctx,
            tenant_id=row["tenant_id"],
            run_id=row["run_id"],
            task_id=task_id,
            event_type="TASK_RETRY_MANUAL",
            to_status="QUEUED",
            actor=str(ctx.principal_id or ctx.subject),
        )

    return {"task_id": str(task_id), "status": "QUEUED"}


def _verify_callback_signature(request: TaskCallbackRequest) -> None:
    """Verify the HMAC signature of a robot callback when a secret is configured.

    The signed message is ``f"{sequence_token}.{kind}"``. If no
    ``DIBASO_ROBOT_CALLBACK_SECRET`` is set (dev), signature is not required.
    """
    import hmac
    import os

    secret = os.environ.get("DIBASO_ROBOT_CALLBACK_SECRET")
    if not secret:
        return
    if not request.signature:
        raise AppError("WF_ROBOT_CALLBACK_SIGNATURE_INVALID", meta={"reason": "missing"})
    message = f"{request.sequence_token}.{request.kind}".encode()
    expected = hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, request.signature):
        raise AppError("WF_ROBOT_CALLBACK_SIGNATURE_INVALID", meta={"reason": "mismatch"})


@router.post("/workflow-tasks/{task_id}/callback", status_code=200)
@log_call("robot_callback")
async def robot_callback(
    task_id: uuid.UUID,
    request: TaskCallbackRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    """Resume a WAITING_CALLBACK task from an asynchronous robot/external reply.

    Guards against out-of-order or stale resumes via the dispatch
    ``sequence_token`` and an optional HMAC signature. ``kind=progress`` records
    feedback and leaves the task waiting (ROS 2 Action feedback). An authorized
    operator may set ``override=true`` to force completion when hardware is
    physically degraded, bypassing the sequence-token check.
    """
    with start_named_span("workflow.robot_callback", attributes={"dibaso.entity": "workflow_task"}):
        now = datetime.now(timezone.utc)
        actor = request.actor or str(ctx.principal_id or ctx.subject)
        is_override = bool(request.override) and ctx.has_any_role("platform_admin", "robot_operator")

        if not is_override:
            _verify_callback_signature(request)

        sql_load = f"""
        SELECT run_id, node_key, tenant_id, output_json
        FROM workflow.biz_task_instance
        WHERE task_id = $1 AND status = '{TaskStatus.WAITING_CALLBACK.value}'
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql_load, task_id)
        if not row:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": TaskStatus.WAITING_CALLBACK.value})

        dispatch = row["output_json"]
        if isinstance(dispatch, str):
            dispatch = json.loads(dispatch) if dispatch else {}
        dispatch = dispatch or {}
        expected_token = dispatch.get("sequence_token")

        # Sequence-token guard: reject out-of-order / stale resumes. An operator
        # override deliberately bypasses this (hardware emergency).
        if not is_override and expected_token is not None and request.sequence_token != expected_token:
            raise AppError(
                "WF_ROBOT_CALLBACK_CONFLICT",
                meta={"expected": str(expected_token), "received": request.sequence_token},
            )

        # Progress feedback: record and leave the task waiting.
        if request.kind == "progress":
            await emit_run_event(
                pool, ctx,
                tenant_id=row["tenant_id"],
                run_id=row["run_id"],
                task_id=task_id,
                event_type="ROBOT_PROGRESS",
                from_status=TaskStatus.WAITING_CALLBACK.value,
                to_status=TaskStatus.WAITING_CALLBACK.value,
                actor=actor,
                data_json=request.output_json or {},
            )
            return {"task_id": str(task_id), "status": TaskStatus.WAITING_CALLBACK.value}

        failed = request.kind == "failed" or request.error_json is not None
        canceled = request.kind == "canceled"

        if canceled:
            new_status = TaskStatus.CANCELED.value
            event_type = "ROBOT_CANCELED"
            result_json = {"canceled_by": actor, "override": is_override}
        elif failed:
            new_status = TaskStatus.FAILED.value
            event_type = "ROBOT_FAILED"
            result_json = request.error_json or {"error": "robot_failed"}
        else:
            new_status = TaskStatus.COMPLETED.value
            event_type = "ROBOT_COMPLETED"
            result_json = {**dispatch, "result": request.output_json or {}, "completed_by": actor}

        sql_finish = f"""
        UPDATE workflow.biz_task_instance
        SET status = $2, ended_at = $3, output_json = $4
        WHERE task_id = $1 AND status = '{TaskStatus.WAITING_CALLBACK.value}'
        RETURNING task_id
        """
        async with rls_connection(pool, ctx) as conn:
            finished = await conn.fetchrow(
                sql_finish, task_id, new_status, now, json.dumps(result_json)
            )
        if not finished:
            raise AppError("WF_TASK_NOT_FOUND", meta={"state": TaskStatus.WAITING_CALLBACK.value})

        await emit_run_event(
            pool, ctx,
            tenant_id=row["tenant_id"],
            run_id=row["run_id"],
            task_id=task_id,
            event_type=event_type,
            from_status=TaskStatus.WAITING_CALLBACK.value,
            to_status=new_status,
            actor=actor,
            data_json={"override": is_override},
        )

        # Resume the DAG so downstream / compensation branches proceed.
        await _resume_run(pool, ctx, row["run_id"], row["tenant_id"])

    return {"task_id": str(task_id), "status": new_status}
@log_call("add_run_comment")
async def add_run_comment(
    run_id: uuid.UUID,
    body: dict,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict:
    with start_named_span("workflow.add_run_comment", attributes={"dibaso.entity": "workflow_run"}):
        sql = """
        SELECT collab_thread_id FROM workflow.biz_workflow_run WHERE run_id = $1
        """
        async with rls_connection(pool, ctx) as conn:
            row = await conn.fetchrow(sql, run_id)
        if not row or not row["collab_thread_id"]:
            raise AppError("WF_RUN_NO_THREAD")

        from dibaso_collaboration.contracts import CommentCreateRequest
        from dibaso_collaboration.services import add_comment_with_event

        comment_request = CommentCreateRequest(
            thread_id=row["collab_thread_id"],
            body_markdown=body.get("body_markdown", ""),
        )
        comment = await add_comment_with_event(pool, ctx, comment_request)

    return {"comment_id": str(comment.comment_id), "thread_id": str(row["collab_thread_id"])}
