"""Request and response models of the collaboration API."""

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


class ThreadCreateRequest(BaseModel):
    resource_urn: str
    thread_kind: ThreadKind = ThreadKind.DISCUSSION
    visibility_scope: VisibilityScope = VisibilityScope.TENANT_INTERNAL
    group_id: uuid.UUID | None = None
    initial_comment: str | None = None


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
    event_type: str | None = None
    event_subject: str | None = None
    event_resource_urn: str | None = None
    event_time: datetime | None = None
