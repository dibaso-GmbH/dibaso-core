"""Pydantic request/response contracts for the Collaboration API."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from dibaso_collaboration.models import (
    DeliveryState,
    SelectorType,
    ThreadKind,
    ThreadStatus,
    VisibilityScope,
)

# ── Threads ──────────────────────────────────────────────────────────────────


class ThreadCreateRequest(BaseModel):
    resource_urn: str
    thread_kind: ThreadKind = ThreadKind.DISCUSSION
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_INTERNAL
    group_id: uuid.UUID | None = None
    initial_comment: str | None = Field(
        default=None, description="Optional first comment body (Markdown)"
    )


class ThreadResponse(BaseModel):
    thread_id: uuid.UUID
    tenant_id: uuid.UUID
    resource_urn: str
    thread_kind: ThreadKind
    visibility_scope: VisibilityScope
    group_id: uuid.UUID | None = None
    status: ThreadStatus
    created_by: uuid.UUID | None = None
    created_at: datetime
    updated_at: datetime


# ── Comments ─────────────────────────────────────────────────────────────────


class CommentCreateRequest(BaseModel):
    thread_id: uuid.UUID
    body_markdown: str
    parent_comment_id: uuid.UUID | None = None
    mentions: list[uuid.UUID] = Field(default_factory=list)


class CommentResponse(BaseModel):
    comment_id: uuid.UUID
    thread_id: uuid.UUID
    parent_comment_id: uuid.UUID | None = None
    author_principal_id: uuid.UUID
    body_markdown: str
    mentions_json: list = Field(default_factory=list)
    is_system_generated: bool = False
    edited_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


# ── Annotations ──────────────────────────────────────────────────────────────


class AnnotationCreateRequest(BaseModel):
    resource_urn: str
    selector_type: SelectorType
    target_selector_json: dict
    body_markdown: str | None = None
    thread_id: uuid.UUID | None = None
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_INTERNAL


class AnnotationResponse(BaseModel):
    annotation_id: uuid.UUID
    tenant_id: uuid.UUID
    resource_urn: str
    thread_id: uuid.UUID | None = None
    author_principal_id: uuid.UUID
    body_markdown: str | None = None
    target_selector_json: dict
    selector_type: SelectorType
    state_json: dict | None = None
    created_at: datetime
    updated_at: datetime


# ── Inbox ────────────────────────────────────────────────────────────────────


class InboxItemResponse(BaseModel):
    inbox_id: uuid.UUID
    tenant_id: uuid.UUID
    principal_id: uuid.UUID
    event_id: uuid.UUID
    delivery_state: DeliveryState
    read_at: datetime | None = None
    dismissed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    # Joined from notification_event
    event_type: str | None = None
    event_subject: str | None = None
    event_resource_urn: str | None = None
    event_time: datetime | None = None


class InboxMarkReadRequest(BaseModel):
    inbox_id: uuid.UUID


# ── Groups ───────────────────────────────────────────────────────────────────


class GroupCreateRequest(BaseModel):
    group_type: str
    name: str
    visibility_scope: VisibilityScope = VisibilityScope.GROUP_SHARED
    context_entity_type: str | None = None
    context_entity_id: str | None = None


class GroupResponse(BaseModel):
    group_id: uuid.UUID
    tenant_id: uuid.UUID
    group_type: str
    name: str
    system_managed: bool = False
    context_entity_type: str | None = None
    context_entity_id: str | None = None
    visibility_scope: VisibilityScope
    created_by: uuid.UUID | None = None
    created_at: datetime
    updated_at: datetime


# ── Resource Links ───────────────────────────────────────────────────────────


class ResourceLinkCreateRequest(BaseModel):
    resource_urn: str
    group_id: uuid.UUID
    resource_kind: str
    visibility_scope: VisibilityScope
    entity_type: str | None = None
    entity_id: str | None = None
    owner_principal_id: uuid.UUID | None = None
    metadata_json: dict = Field(default_factory=dict)


class ResourceLinkResponse(BaseModel):
    resource_urn: str
    group_id: uuid.UUID
    tenant_id: uuid.UUID
    resource_kind: str
    entity_type: str | None = None
    entity_id: str | None = None
    visibility_scope: VisibilityScope
    owner_principal_id: uuid.UUID | None = None
    metadata_json: dict = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


# ── Notification Events ──────────────────────────────────────────────────────


class NotificationEventResponse(BaseModel):
    event_id: uuid.UUID
    tenant_id: uuid.UUID
    type: str
    source: str
    subject: str | None = None
    resource_urn: str | None = None
    actor_principal_id: uuid.UUID | None = None
    data_json: dict = Field(default_factory=dict)
    time: datetime
    trace_id: str | None = None
