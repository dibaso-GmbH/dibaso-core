"""Threads, comments and annotations: checked against the visibility rules, written, and announced as a ``collab.<kind>.created`` notification event."""

import json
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
from dibaso_collaboration.repository import (
    annotation_from_row,
    comment_from_row,
    create_notification_event,
    fetch_rows,
    get_thread,
)
from dibaso_collaboration.selectors import validate_selector


async def _announce(
    pool: Any, ctx: SecurityContext, kind: str, resource_urn: str, data: dict
) -> None:
    await create_notification_event(
        pool,
        ctx,
        type=f"collab.{kind}.created",
        source="core_api",
        tenant_id=ctx.tenant_id,
        subject=f"notification.collab.{kind}_created",
        resource_urn=resource_urn,
        actor_principal_id=ctx.principal_id,
        data_json=data,
    )


@log_call("create_thread_with_event")
async def create_thread_with_event(
    pool: Any, ctx: SecurityContext, request: ThreadCreateRequest
) -> ThreadResponse:
    assert_scope_access(ctx, request.visibility_scope)
    resource_links = await fetch_rows(
        pool,
        ctx,
        "SELECT visibility_scope FROM collab.resource_link WHERE resource_urn = $1 AND tenant_id = $2",
        request.resource_urn,
        ctx.tenant_id,
    )
    for (resource_scope,) in resource_links:
        if not check_visibility_inheritance(request.visibility_scope, resource_scope):
            raise AppError(
                "COLLAB_SCOPE_WIDER_THAN_RESOURCE",
                meta={
                    "scope": request.visibility_scope,
                    "resource_scope": resource_scope,
                    "resource_urn": request.resource_urn,
                },
            )
    (row,) = await fetch_rows(
        pool,
        ctx,
        """
        INSERT INTO collab.thread (tenant_id, resource_urn, thread_kind, visibility_scope, group_id, created_by)
        VALUES ($1, $2, $3, $4, $5, $6)
        RETURNING *
        """,
        ctx.tenant_id,
        request.resource_urn,
        request.thread_kind,
        request.visibility_scope,
        request.group_id,
        ctx.principal_id,
    )
    thread = ThreadResponse(**row)
    await _announce(pool, ctx, "thread", thread.resource_urn, {"thread_id": str(thread.thread_id)})
    return thread


@log_call("add_comment_with_event")
async def add_comment_with_event(
    pool: Any, ctx: SecurityContext, request: CommentCreateRequest
) -> CommentResponse:
    thread = await get_thread(pool, ctx, request.thread_id)
    assert_scope_access(ctx, thread.visibility_scope)
    mentions = [str(m) for m in request.mentions]
    for principal_id, link_type in await fetch_rows(
        pool, ctx, "SELECT * FROM collab.principal_link_types($1)", request.mentions
    ):
        assert_mention_visibility(principal_id, link_type, thread.visibility_scope)
    (row,) = await fetch_rows(
        pool,
        ctx,
        """
        INSERT INTO collab.comment (thread_id, parent_comment_id, author_principal_id, body_markdown, mentions_json)
        VALUES ($1, $2, $3, $4, $5::jsonb)
        RETURNING *
        """,
        thread.thread_id,
        request.parent_comment_id,
        ctx.principal_id,
        request.body_markdown,
        json.dumps(mentions),
    )
    comment = comment_from_row(row)
    await _announce(
        pool,
        ctx,
        "comment",
        thread.resource_urn,
        {
            "thread_id": str(thread.thread_id),
            "comment_id": str(comment.comment_id),
            "mentions": mentions,
        },
    )
    return comment


@log_call("create_annotation_with_event")
async def create_annotation_with_event(
    pool: Any, ctx: SecurityContext, request: AnnotationCreateRequest
) -> AnnotationResponse:
    selector = validate_selector(request.selector_type, request.target_selector_json)
    if request.thread_id:
        assert_scope_access(ctx, (await get_thread(pool, ctx, request.thread_id)).visibility_scope)
    (row,) = await fetch_rows(
        pool,
        ctx,
        """
        INSERT INTO collab.annotation (tenant_id, resource_urn, thread_id, author_principal_id,
                                       body_markdown, target_selector_json, selector_type)
        VALUES ($1, $2, $3, $4, $5, $6::jsonb, $7)
        RETURNING *
        """,
        ctx.tenant_id,
        request.resource_urn,
        request.thread_id,
        ctx.principal_id,
        request.body_markdown,
        json.dumps(selector),
        request.selector_type,
    )
    annotation = annotation_from_row(row)
    await _announce(
        pool,
        ctx,
        "annotation",
        annotation.resource_urn,
        {"annotation_id": str(annotation.annotation_id)},
    )
    return annotation
