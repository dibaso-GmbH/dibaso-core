"""Async repository functions for collaboration tables.

All functions use ``rls_connection(pool, ctx)`` for tenant isolation.
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.ui_messages import resolve as resolve_ui_message

from dibaso_collaboration.authorization import assert_scope_access, can_access_with_scope
from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    AnnotationResponse,
    CommentCreateRequest,
    CommentResponse,
    InboxItemResponse,
    ThreadCreateRequest,
    ThreadResponse,
)

# ── Threads ──────────────────────────────────────────────────────────────────


@log_call("create_thread")
async def create_thread(
    pool: Any, ctx: SecurityContext, request: ThreadCreateRequest
) -> ThreadResponse:
    sql = """
    INSERT INTO collab.thread (tenant_id, resource_urn, thread_kind, visibility_scope, group_id, created_by)
    VALUES ($1, $2, $3, $4, $5, $6)
    RETURNING *
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            ctx.tenant_id,
            request.resource_urn,
            str(request.thread_kind),
            str(request.visibility_scope),
            request.group_id,
            ctx.principal_id,
        )
    return _thread_from_row(row)


@log_call("get_threads")
async def get_threads(pool: Any, ctx: SecurityContext, resource_urn: str) -> list[ThreadResponse]:
    sql = """
    SELECT * FROM collab.thread
    WHERE resource_urn = $1
    ORDER BY created_at DESC
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, resource_urn)
    return [_thread_from_row(r) for r in rows if can_access_with_scope(ctx, r["visibility_scope"])]


@log_call("get_thread")
async def get_thread(pool: Any, ctx: SecurityContext, thread_id: uuid.UUID) -> ThreadResponse:
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            "SELECT * FROM collab.thread WHERE thread_id = $1 AND tenant_id = $2",
            thread_id,
            ctx.tenant_id,
        )
    if row is None:
        raise AppError("COLLAB_THREAD_NOT_FOUND", meta={"thread_id": str(thread_id)})
    return _thread_from_row(row)


@log_call("get_resource_scopes")
async def get_resource_scopes(pool: Any, ctx: SecurityContext, resource_urn: str) -> list[str]:
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(
            "SELECT visibility_scope FROM collab.resource_link WHERE resource_urn = $1 AND tenant_id = $2",
            resource_urn,
            ctx.tenant_id,
        )
    return [r["visibility_scope"] for r in rows]


@log_call("get_principal_link_types")
async def get_principal_link_types(
    pool: Any, ctx: SecurityContext, principal_ids: list[uuid.UUID]
) -> list[tuple[uuid.UUID, str]]:
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch("SELECT * FROM collab.principal_link_types($1)", principal_ids)
    return [(r["principal_id"], r["link_type"]) for r in rows]


def _thread_from_row(row: Any) -> ThreadResponse:
    return ThreadResponse(
        thread_id=row["thread_id"],
        tenant_id=row["tenant_id"],
        resource_urn=row["resource_urn"],
        thread_kind=row["thread_kind"],
        visibility_scope=row["visibility_scope"],
        group_id=row["group_id"],
        status=row["status"],
        created_by=row["created_by"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


# ── Comments ─────────────────────────────────────────────────────────────────


@log_call("create_comment")
async def create_comment(
    pool: Any, ctx: SecurityContext, request: CommentCreateRequest
) -> CommentResponse:
    mentions_json = json.dumps([str(m) for m in request.mentions])
    sql = """
    INSERT INTO collab.comment (thread_id, parent_comment_id, author_principal_id, body_markdown, mentions_json)
    VALUES ($1, $2, $3, $4, $5::jsonb)
    RETURNING *
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            request.thread_id,
            request.parent_comment_id,
            ctx.principal_id,
            request.body_markdown,
            mentions_json,
        )
    return _comment_from_row(row)


@log_call("get_comments")
async def get_comments(
    pool: Any, ctx: SecurityContext, thread_id: uuid.UUID
) -> list[CommentResponse]:
    sql = """
    SELECT * FROM collab.comment
    WHERE thread_id = $1
    ORDER BY created_at ASC
    """
    assert_scope_access(ctx, (await get_thread(pool, ctx, thread_id)).visibility_scope)
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, thread_id)
    return [_comment_from_row(r) for r in rows]


def _comment_from_row(row: Any) -> CommentResponse:
    return CommentResponse(
        comment_id=row["comment_id"],
        thread_id=row["thread_id"],
        parent_comment_id=row["parent_comment_id"],
        author_principal_id=row["author_principal_id"],
        body_markdown=row["body_markdown"],
        mentions_json=json.loads(row["mentions_json"]),
        is_system_generated=row["is_system_generated"],
        edited_at=row["edited_at"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


# ── Annotations ──────────────────────────────────────────────────────────────


@log_call("create_annotation")
async def create_annotation(
    pool: Any, ctx: SecurityContext, request: AnnotationCreateRequest
) -> AnnotationResponse:
    sql = """
    INSERT INTO collab.annotation (tenant_id, resource_urn, thread_id, author_principal_id,
                                   body_markdown, target_selector_json, selector_type)
    VALUES ($1, $2, $3, $4, $5, $6::jsonb, $7)
    RETURNING *
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            ctx.tenant_id,
            request.resource_urn,
            request.thread_id,
            ctx.principal_id,
            request.body_markdown,
            json.dumps(request.target_selector_json),
            str(request.selector_type),
        )
    return _annotation_from_row(row)


@log_call("get_annotations")
async def get_annotations(
    pool: Any, ctx: SecurityContext, resource_urn: str
) -> list[AnnotationResponse]:
    sql = """
    SELECT * FROM collab.annotation
    WHERE resource_urn = $1
    ORDER BY created_at DESC
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, resource_urn)
    return [_annotation_from_row(r) for r in rows]


def _annotation_from_row(row: Any) -> AnnotationResponse:
    return AnnotationResponse(
        annotation_id=row["annotation_id"],
        tenant_id=row["tenant_id"],
        resource_urn=row["resource_urn"],
        thread_id=row["thread_id"],
        author_principal_id=row["author_principal_id"],
        body_markdown=row["body_markdown"],
        target_selector_json=json.loads(row["target_selector_json"]),
        selector_type=row["selector_type"],
        state_json=json.loads(row["state_json"] or "null"),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


# ── Inbox ────────────────────────────────────────────────────────────────────


def notification_subject(row: Any, locale: str) -> str | None:
    """The event's subject key resolved with its data and resource URN as parameters."""
    if row["subject"] is None:
        return None
    params = {**json.loads(row["data_json"]), "resource_urn": row["resource_urn"]}
    return resolve_ui_message(row["subject"], locale, **params)


@log_call("get_inbox")
async def get_inbox(pool: Any, ctx: SecurityContext, limit: int = 50) -> list[InboxItemResponse]:
    sql = """
    SELECT i.*, e.type AS event_type, e.subject, e.resource_urn, e.time AS event_time, e.data_json
    FROM collab.notification_inbox i
    JOIN collab.notification_event e ON e.event_id = i.event_id
    WHERE i.tenant_id = $1 AND i.principal_id = $2
    ORDER BY i.created_at DESC
    LIMIT $3
    """
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, ctx.tenant_id, ctx.principal_id, limit)
    return [
        InboxItemResponse(
            inbox_id=r["inbox_id"],
            tenant_id=r["tenant_id"],
            principal_id=r["principal_id"],
            event_id=r["event_id"],
            delivery_state=r["delivery_state"],
            read_at=r["read_at"],
            dismissed_at=r["dismissed_at"],
            created_at=r["created_at"],
            updated_at=r["updated_at"],
            event_type=r["event_type"],
            event_subject=notification_subject(r, ctx.locale),
            event_resource_urn=r["resource_urn"],
            event_time=r["event_time"],
        )
        for r in rows
    ]


@log_call("mark_inbox_read")
async def mark_inbox_read(pool: Any, ctx: SecurityContext, inbox_id: uuid.UUID) -> None:
    sql = """
    UPDATE collab.notification_inbox
    SET delivery_state = 'READ', read_at = $2, updated_at = $2
    WHERE inbox_id = $1 AND tenant_id = $3 AND principal_id = $4
    """
    now = datetime.now(UTC)
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, inbox_id, now, ctx.tenant_id, ctx.principal_id)


@log_call("dismiss_inbox")
async def dismiss_inbox(pool: Any, ctx: SecurityContext, inbox_id: uuid.UUID) -> None:
    sql = """
    UPDATE collab.notification_inbox
    SET delivery_state = 'DISMISSED', dismissed_at = $2, updated_at = $2
    WHERE inbox_id = $1 AND tenant_id = $3 AND principal_id = $4
    """
    now = datetime.now(UTC)
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(sql, inbox_id, now, ctx.tenant_id, ctx.principal_id)


# ── Notification Events ──────────────────────────────────────────────────────


@log_call("create_notification_event")
async def create_notification_event(
    pool: Any,
    ctx: SecurityContext,
    *,
    type: str,
    source: str,
    tenant_id: uuid.UUID,
    subject: str | None = None,
    resource_urn: str | None = None,
    actor_principal_id: uuid.UUID | None = None,
    data_json: dict | None = None,
    trace_id: str | None = None,
) -> uuid.UUID:
    sql = """
    INSERT INTO collab.notification_event
        (tenant_id, type, source, subject, resource_urn, actor_principal_id, data_json, trace_id)
    VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8)
    RETURNING event_id
    """
    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            tenant_id,
            type,
            source,
            subject,
            resource_urn,
            actor_principal_id,
            json.dumps(data_json or {}),
            trace_id,
        )
    return row["event_id"]


@log_call("fan_out_inbox")
async def fan_out_inbox(
    pool: Any,
    ctx: SecurityContext,
    event_id: uuid.UUID,
    recipient_ids: list[uuid.UUID],
    tenant_id: uuid.UUID,
) -> int:
    """Create inbox rows for each recipient. Idempotent: skips existing rows."""
    sql = """
    INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id)
    VALUES ($1, $2, $3)
    ON CONFLICT DO NOTHING
    """
    count = 0
    async with rls_connection(pool, ctx) as conn:
        for pid in recipient_ids:
            result = await conn.execute(sql, tenant_id, pid, event_id)
            if result and "INSERT" in result:
                count += 1
    return count
