"""Collaboration Foundation API routes."""

from __future__ import annotations
from dibaso_common.observability import log_call

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Query, Response
from fastapi.responses import StreamingResponse

from dibaso_common.errors import AppError
from dibaso_common.observability import start_named_span
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    AnnotationResponse,
    CommentCreateRequest,
    CommentResponse,
    InboxItemResponse,
    InboxMarkReadRequest,
    ThreadCreateRequest,
    ThreadResponse,
)
from dibaso_collaboration.repository import (
    dismiss_inbox,
    get_annotations,
    get_comments,
    get_inbox,
    get_threads,
    mark_inbox_read,
)
from dibaso_collaboration.services import (
    add_comment_with_event,
    create_annotation_with_event,
    create_thread_with_event,
)
from dibaso_collaboration.sse import collaboration_event_stream

router = APIRouter(prefix="/v1/collab", tags=["collaboration"])

_pool: Any = None


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


async def _require_pool() -> Any:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


# ── Threads ──────────────────────────────────────────────────────────────────

@router.post("/threads", response_model=ThreadResponse, status_code=201)
@log_call("create_thread")
async def create_thread(
    request: ThreadCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> ThreadResponse:
    with start_named_span("collab.create_thread", attributes={"dibaso.entity": "thread"}):
        return await create_thread_with_event(pool, ctx, request)


@router.get("/threads", response_model=list[ThreadResponse])
@log_call("list_threads")
async def list_threads(
    resource_urn: str = Query(..., description="Resource URN to list threads for"),
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> list[ThreadResponse]:
    with start_named_span("collab.list_threads", attributes={"dibaso.entity": "thread"}):
        return await get_threads(pool, ctx, resource_urn)


# ── Comments ─────────────────────────────────────────────────────────────────

@router.post("/comments", response_model=CommentResponse, status_code=201)
@log_call("create_comment")
async def create_comment(
    request: CommentCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> CommentResponse:
    with start_named_span("collab.create_comment", attributes={"dibaso.entity": "comment"}):
        return await add_comment_with_event(pool, ctx, request)


@router.get("/comments", response_model=list[CommentResponse])
@log_call("list_comments")
async def list_comments(
    thread_id: uuid.UUID = Query(..., description="Thread to list comments for"),
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> list[CommentResponse]:
    with start_named_span("collab.list_comments", attributes={"dibaso.entity": "comment"}):
        return await get_comments(pool, ctx, thread_id)


# ── Annotations ──────────────────────────────────────────────────────────────

@router.post("/annotations", response_model=AnnotationResponse, status_code=201)
@log_call("create_annotation")
async def create_annotation(
    request: AnnotationCreateRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> AnnotationResponse:
    with start_named_span("collab.create_annotation", attributes={"dibaso.entity": "annotation"}):
        return await create_annotation_with_event(pool, ctx, request)


@router.get("/annotations", response_model=list[AnnotationResponse])
@log_call("list_annotations")
async def list_annotations(
    resource_urn: str = Query(..., description="Resource URN to list annotations for"),
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> list[AnnotationResponse]:
    with start_named_span("collab.list_annotations", attributes={"dibaso.entity": "annotation"}):
        return await get_annotations(pool, ctx, resource_urn)


# ── Inbox ────────────────────────────────────────────────────────────────────

@router.get("/inbox", response_model=list[InboxItemResponse])
@log_call("list_inbox")
async def list_inbox(
    limit: int = Query(50, ge=1, le=200),
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> list[InboxItemResponse]:
    with start_named_span("collab.list_inbox", attributes={"dibaso.entity": "inbox"}):
        return await get_inbox(pool, ctx, limit)


@router.post("/inbox/{inbox_id}/read", status_code=204)
@log_call("mark_read")
async def mark_read(
    inbox_id: uuid.UUID,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> Response:
    with start_named_span("collab.mark_inbox_read", attributes={"dibaso.entity": "inbox"}):
        await mark_inbox_read(pool, ctx, inbox_id)
    return Response(status_code=204)


@router.post("/inbox/{inbox_id}/dismiss", status_code=204)
@log_call("dismiss")
async def dismiss(
    inbox_id: uuid.UUID,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> Response:
    with start_named_span("collab.dismiss_inbox", attributes={"dibaso.entity": "inbox"}):
        await dismiss_inbox(pool, ctx, inbox_id)
    return Response(status_code=204)


# ── SSE Stream ───────────────────────────────────────────────────────────────

@router.get("/stream")
@log_call("collab_stream")
async def collab_stream(
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> StreamingResponse:
    return StreamingResponse(
        collaboration_event_stream(pool, ctx),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
