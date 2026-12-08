"""High-level service functions that combine repository + authorization + events.

These are the entry points that core_api routes and job_worker will call.
"""

from __future__ import annotations

import uuid
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.authorization import (
    assert_mention_visibility,
    assert_scope_access,
    check_visibility_inheritance,
)
from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    AnnotationResponse,
    CommentCreateRequest,
    CommentResponse,
    ThreadCreateRequest,
    ThreadResponse,
)
from dibaso_collaboration.events import (
    annotation_created_event,
    comment_created_event,
    thread_created_event,
)
from dibaso_collaboration.repository import (
    create_annotation,
    create_comment,
    create_notification_event,
    create_thread,
    fan_out_inbox,
    get_principal_link_types,
    get_resource_scopes,
    get_thread,
)
from dibaso_collaboration.selectors import validate_selector


@log_call("create_thread_with_event")
async def create_thread_with_event(
    pool: Any,
    ctx: SecurityContext,
    request: ThreadCreateRequest,
) -> ThreadResponse:
    """Create a thread and emit a notification event."""
    assert_scope_access(ctx, request.visibility_scope)
    for resource_scope in await get_resource_scopes(pool, ctx, request.resource_urn):
        if not check_visibility_inheritance(request.visibility_scope, resource_scope):
            raise AppError(
                "COLLAB_SCOPE_WIDER_THAN_RESOURCE",
                meta={
                    "scope": request.visibility_scope,
                    "resource_scope": resource_scope,
                    "resource_urn": request.resource_urn,
                },
            )
    thread = await create_thread(pool, ctx, request)

    envelope = thread_created_event(
        tenant_id=thread.tenant_id,
        thread_id=thread.thread_id,
        resource_urn=thread.resource_urn,
        actor=ctx.principal_id,
    )
    await create_notification_event(
        pool,
        ctx,
        type=envelope.type,
        source=envelope.source,
        tenant_id=thread.tenant_id,
        subject=envelope.subject,
        resource_urn=thread.resource_urn,
        actor_principal_id=ctx.principal_id,
        data_json=envelope.data,
    )
    return thread


@log_call("add_comment_with_event")
async def add_comment_with_event(
    pool: Any,
    ctx: SecurityContext,
    request: CommentCreateRequest,
) -> CommentResponse:
    """Create a comment and emit a notification event."""
    thread = await get_thread(pool, ctx, request.thread_id)
    assert_scope_access(ctx, thread.visibility_scope)
    for principal_id, link_type in await get_principal_link_types(pool, ctx, request.mentions):
        assert_mention_visibility(principal_id, link_type, thread.visibility_scope)
    comment = await create_comment(pool, ctx, request)

    envelope = comment_created_event(
        tenant_id=ctx.tenant_id,
        thread_id=comment.thread_id,
        comment_id=comment.comment_id,
        resource_urn=thread.resource_urn,
        actor=ctx.principal_id,
        mentions=[uuid.UUID(m) for m in comment.mentions_json] if comment.mentions_json else None,
    )
    await create_notification_event(
        pool,
        ctx,
        type=envelope.type,
        source=envelope.source,
        tenant_id=ctx.tenant_id,
        subject=envelope.subject,
        resource_urn=envelope.resource_urn,
        actor_principal_id=ctx.principal_id,
        data_json=envelope.data,
    )
    return comment


@log_call("create_annotation_with_event")
async def create_annotation_with_event(
    pool: Any,
    ctx: SecurityContext,
    request: AnnotationCreateRequest,
) -> AnnotationResponse:
    """Validate selector, create annotation, and emit a notification event."""
    if request.thread_id:
        assert_scope_access(ctx, (await get_thread(pool, ctx, request.thread_id)).visibility_scope)
    request = request.model_copy(
        update={
            "target_selector_json": validate_selector(
                request.selector_type, request.target_selector_json
            )
        }
    )
    annotation = await create_annotation(pool, ctx, request)

    envelope = annotation_created_event(
        tenant_id=annotation.tenant_id,
        annotation_id=annotation.annotation_id,
        resource_urn=annotation.resource_urn,
        actor=ctx.principal_id,
    )
    await create_notification_event(
        pool,
        ctx,
        type=envelope.type,
        source=envelope.source,
        tenant_id=annotation.tenant_id,
        subject=envelope.subject,
        resource_urn=annotation.resource_urn,
        actor_principal_id=ctx.principal_id,
        data_json=envelope.data,
    )
    return annotation


@log_call("process_notification_fan_out")
async def process_notification_fan_out(
    pool: Any,
    ctx: SecurityContext,
    event_id: uuid.UUID,
    recipient_ids: list[uuid.UUID],
    tenant_id: uuid.UUID,
) -> int:
    """Fan out a notification event to the given recipients."""
    return await fan_out_inbox(pool, ctx, event_id, recipient_ids, tenant_id)
