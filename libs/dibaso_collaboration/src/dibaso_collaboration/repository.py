"""Collaboration reads and notification writes; every query runs in ``rls_connection`` and binds the caller's tenant (and principal for inbox rows)."""

import json
import uuid
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.ui_messages import resolve as resolve_ui_message

from dibaso_collaboration.authorization import assert_scope_access, can_access_with_scope
from dibaso_collaboration.contracts import (
    AnnotationResponse,
    CommentResponse,
    InboxItemResponse,
    ThreadResponse,
)


async def fetch_rows(pool: Any, ctx: SecurityContext, sql: str, *args: Any) -> list:
    async with rls_connection(pool, ctx) as conn:
        return await conn.fetch(sql, *args)


def comment_from_row(row: Any) -> CommentResponse:
    return CommentResponse(**{**row, "mentions_json": json.loads(row["mentions_json"])})


def annotation_from_row(row: Any) -> AnnotationResponse:
    return AnnotationResponse(
        **{
            **row,
            "target_selector_json": json.loads(row["target_selector_json"]),
            "state_json": json.loads(row["state_json"] or "null"),
        }
    )


def notification_subject(row: Any, locale: str) -> str | None:
    """The event's subject key resolved with its data and resource URN as parameters."""
    if row["subject"] is None:
        return None
    params = {**json.loads(row["data_json"]), "resource_urn": row["resource_urn"]}
    return resolve_ui_message(row["subject"], locale, **params)


@log_call("get_thread")
async def get_thread(pool: Any, ctx: SecurityContext, thread_id: uuid.UUID) -> ThreadResponse:
    rows = await fetch_rows(
        pool,
        ctx,
        "SELECT * FROM collab.thread WHERE thread_id = $1 AND tenant_id = $2",
        thread_id,
        ctx.tenant_id,
    )
    if not rows:
        raise AppError("COLLAB_THREAD_NOT_FOUND", meta={"thread_id": str(thread_id)})
    return ThreadResponse(**rows[0])


@log_call("get_threads")
async def get_threads(pool: Any, ctx: SecurityContext, resource_urn: str) -> list[ThreadResponse]:
    rows = await fetch_rows(
        pool,
        ctx,
        "SELECT * FROM collab.thread WHERE resource_urn = $1 AND tenant_id = $2 ORDER BY created_at DESC",
        resource_urn,
        ctx.tenant_id,
    )
    return [ThreadResponse(**r) for r in rows if can_access_with_scope(ctx, r["visibility_scope"])]


@log_call("get_comments")
async def get_comments(
    pool: Any, ctx: SecurityContext, thread_id: uuid.UUID
) -> list[CommentResponse]:
    assert_scope_access(ctx, (await get_thread(pool, ctx, thread_id)).visibility_scope)
    rows = await fetch_rows(
        pool,
        ctx,
        "SELECT * FROM collab.comment WHERE thread_id = $1 ORDER BY created_at",
        thread_id,
    )
    return [comment_from_row(r) for r in rows]


@log_call("get_annotations")
async def get_annotations(
    pool: Any, ctx: SecurityContext, resource_urn: str
) -> list[AnnotationResponse]:
    rows = await fetch_rows(
        pool,
        ctx,
        "SELECT * FROM collab.annotation WHERE resource_urn = $1 AND tenant_id = $2 ORDER BY created_at DESC",
        resource_urn,
        ctx.tenant_id,
    )
    return [annotation_from_row(r) for r in rows]


@log_call("get_inbox")
async def get_inbox(pool: Any, ctx: SecurityContext, limit: int = 50) -> list[InboxItemResponse]:
    rows = await fetch_rows(
        pool,
        ctx,
        """
        SELECT i.*, e.type AS event_type, e.subject, e.resource_urn, e.time AS event_time, e.data_json
        FROM collab.notification_inbox i
        JOIN collab.notification_event e ON e.event_id = i.event_id
        WHERE i.tenant_id = $1 AND i.principal_id = $2
        ORDER BY i.created_at DESC
        LIMIT $3
        """,
        ctx.tenant_id,
        ctx.principal_id,
        limit,
    )
    return [
        InboxItemResponse(
            **r,
            event_subject=notification_subject(r, ctx.locale),
            event_resource_urn=r["resource_urn"],
        )
        for r in rows
    ]


async def _set_inbox_state(
    pool: Any, ctx: SecurityContext, inbox_id: uuid.UUID, state: str
) -> None:
    await fetch_rows(
        pool,
        ctx,
        """
        UPDATE collab.notification_inbox
        SET delivery_state = $2, updated_at = now(),
            read_at = CASE WHEN $2 = 'READ' THEN now() ELSE read_at END,
            dismissed_at = CASE WHEN $2 = 'DISMISSED' THEN now() ELSE dismissed_at END
        WHERE inbox_id = $1 AND tenant_id = $3 AND principal_id = $4
        """,
        inbox_id,
        state,
        ctx.tenant_id,
        ctx.principal_id,
    )


@log_call("mark_inbox_read")
async def mark_inbox_read(pool: Any, ctx: SecurityContext, inbox_id: uuid.UUID) -> None:
    await _set_inbox_state(pool, ctx, inbox_id, "READ")


@log_call("dismiss_inbox")
async def dismiss_inbox(pool: Any, ctx: SecurityContext, inbox_id: uuid.UUID) -> None:
    await _set_inbox_state(pool, ctx, inbox_id, "DISMISSED")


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
) -> uuid.UUID:
    """Record an event for the job worker to fan out; *subject* is a ui_messages key."""
    rows = await fetch_rows(
        pool,
        ctx,
        """
        INSERT INTO collab.notification_event
            (tenant_id, type, source, subject, resource_urn, actor_principal_id, data_json)
        VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb)
        RETURNING event_id
        """,
        tenant_id,
        type,
        source,
        subject,
        resource_urn,
        actor_principal_id,
        json.dumps(data_json or {}),
    )
    return rows[0]["event_id"]
