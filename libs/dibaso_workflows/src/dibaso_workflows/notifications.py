"""Workflow notification helpers that delegate to collab services.

All notifications flow through collab.notification_event → notification_inbox →
job_worker delivery. This module NEVER sends push/email directly.
"""

from __future__ import annotations
from dibaso_common.observability import log_call

import uuid
from typing import Any

from dibaso_common.eventing import EventCategory, build_envelope
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.repository import create_notification_event, fan_out_inbox


@log_call("notify_task_waiting")
async def notify_task_waiting(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    task_id: uuid.UUID,
    node_key: str,
    status: str,
    assignee_ref: str | None = None,
    resource_urn: str | None = None,
) -> None:
    """Emit a notification when a task enters WAITING_APPROVAL or WAITING_INPUT."""
    event_type = f"workflow.task.{status.lower()}"
    await create_notification_event(
        pool, ctx,
        type=event_type,
        source="dibaso_workflows",
        tenant_id=tenant_id,
        subject=f"Task {node_key} requires attention (run {run_id})",
        resource_urn=resource_urn or f"urn:dibaso:workflow:run:{run_id}",
        actor_principal_id=ctx.principal_id,
        data_json={
            "run_id": str(run_id),
            "task_id": str(task_id),
            "node_key": node_key,
            "status": status,
            "assignee_ref": assignee_ref,
        },
    )


@log_call("notify_run_completed")
async def notify_run_completed(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    slug: str,
    resource_urn: str | None = None,
) -> None:
    """Emit a notification when a run completes successfully."""
    await create_notification_event(
        pool, ctx,
        type="workflow.run.completed",
        source="dibaso_workflows",
        tenant_id=tenant_id,
        subject=f"Workflow '{slug}' run completed",
        resource_urn=resource_urn or f"urn:dibaso:workflow:run:{run_id}",
        actor_principal_id=ctx.principal_id,
        data_json={"run_id": str(run_id), "slug": slug},
    )


@log_call("notify_run_failed")
async def notify_run_failed(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    slug: str,
    resource_urn: str | None = None,
) -> None:
    """Emit a notification when a run fails."""
    await create_notification_event(
        pool, ctx,
        type="workflow.run.failed",
        source="dibaso_workflows",
        tenant_id=tenant_id,
        subject=f"Workflow '{slug}' run failed",
        resource_urn=resource_urn or f"urn:dibaso:workflow:run:{run_id}",
        actor_principal_id=ctx.principal_id,
        data_json={"run_id": str(run_id), "slug": slug},
    )


@log_call("notify_task_timed_out")
async def notify_task_timed_out(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    task_id: uuid.UUID,
    node_key: str,
    resource_urn: str | None = None,
) -> None:
    """Emit a notification when a task times out."""
    await create_notification_event(
        pool, ctx,
        type="workflow.task.timed_out",
        source="dibaso_workflows",
        tenant_id=tenant_id,
        subject=f"Task {node_key} timed out (run {run_id})",
        resource_urn=resource_urn or f"urn:dibaso:workflow:run:{run_id}",
        actor_principal_id=ctx.principal_id,
        data_json={
            "run_id": str(run_id),
            "task_id": str(task_id),
            "node_key": node_key,
        },
    )


@log_call("create_run_thread")
async def create_run_thread(
    pool: Any,
    ctx: SecurityContext,
    *,
    tenant_id: uuid.UUID,
    run_id: uuid.UUID,
    slug: str,
    resource_urn: str | None = None,
) -> uuid.UUID:
    """Create a collab.thread for a workflow run."""
    from dibaso_collaboration.contracts import ThreadCreateRequest, ThreadResponse
    from dibaso_collaboration.services import create_thread_with_event

    request = ThreadCreateRequest(
        resource_urn=resource_urn or f"urn:dibaso:workflow:run:{run_id}",
        thread_kind="workflow_run",
        visibility_scope="TENANT_INTERNAL",
        initial_comment=f"Workflow run started: {slug} (run_id: {run_id})",
    )
    thread: ThreadResponse = await create_thread_with_event(pool, ctx, request)
    return thread.thread_id


@log_call("add_task_comment")
async def add_task_comment(
    pool: Any,
    ctx: SecurityContext,
    *,
    thread_id: uuid.UUID,
    task_id: uuid.UUID,
    node_key: str,
    status: str,
) -> uuid.UUID:
    """Add a comment to the run thread when a task enters a WAITING state."""
    from dibaso_collaboration.contracts import CommentCreateRequest, CommentResponse
    from dibaso_collaboration.services import add_comment_with_event

    body = f"**Task `{node_key}`** is now `{status}` (task_id: {task_id}). Action required."
    request = CommentCreateRequest(
        thread_id=thread_id,
        body_markdown=body,
    )
    comment: CommentResponse = await add_comment_with_event(pool, ctx, request)
    return comment.comment_id
