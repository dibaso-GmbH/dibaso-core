"""Unit tests for dibaso_collaboration.contracts (Pydantic DTOs)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from dibaso_collaboration.contracts import (
    AnnotationCreateRequest,
    AnnotationResponse,
    CommentCreateRequest,
    CommentResponse,
    GroupCreateRequest,
    GroupResponse,
    InboxItemResponse,
    InboxMarkReadRequest,
    NotificationEventResponse,
    ResourceLinkCreateRequest,
    ResourceLinkResponse,
    ThreadCreateRequest,
    ThreadResponse,
)
from dibaso_collaboration.models import (
    DeliveryState,
    SelectorType,
    ThreadKind,
    ThreadStatus,
    VisibilityScope,
)

_NOW = datetime.now(timezone.utc)
_UUID = uuid.uuid4()


# ── ThreadCreateRequest ─────────────────────────────────────────────────────

def test_thread_create_request_defaults():
    req = ThreadCreateRequest(
        resource_urn="urn:dibaso:customer:12345",
    )
    assert req.thread_kind == ThreadKind.DISCUSSION
    assert req.visibility_scope == VisibilityScope.TENANT_INTERNAL


def test_thread_create_request_override():
    req = ThreadCreateRequest(
        resource_urn="urn:dibaso:customer:12345",
        thread_kind=ThreadKind.APPROVAL,
        visibility_scope=VisibilityScope.GROUP_SHARED,
    )
    assert req.thread_kind == ThreadKind.APPROVAL
    assert req.visibility_scope == VisibilityScope.GROUP_SHARED


def test_thread_create_request_missing_resource_urn():
    with pytest.raises(ValidationError):
        ThreadCreateRequest()


def test_thread_response_roundtrip():
    resp = ThreadResponse(
        thread_id=_UUID, tenant_id=_UUID,
        resource_urn="urn:dibaso:customer:1",
        thread_kind=ThreadKind.DISCUSSION,
        visibility_scope=VisibilityScope.TENANT_INTERNAL,
        status=ThreadStatus.OPEN,
        created_at=_NOW, updated_at=_NOW,
    )
    assert resp.thread_id == _UUID


# ── CommentCreateRequest ────────────────────────────────────────────────────

def test_comment_create_request_minimal():
    tid = uuid.uuid4()
    req = CommentCreateRequest(thread_id=tid, body_markdown="Hello")
    assert req.thread_id == tid
    assert req.parent_comment_id is None


def test_comment_create_request_with_parent():
    tid = uuid.uuid4()
    pid = uuid.uuid4()
    req = CommentCreateRequest(thread_id=tid, body_markdown="Reply", parent_comment_id=pid)
    assert req.parent_comment_id == pid


def test_comment_create_request_missing_body():
    with pytest.raises(ValidationError):
        CommentCreateRequest(thread_id=uuid.uuid4())


# ── AnnotationCreateRequest ─────────────────────────────────────────────────

def test_annotation_create_request_defaults():
    req = AnnotationCreateRequest(
        resource_urn="urn:dibaso:customer:12345",
        selector_type=SelectorType.WHOLE_RESOURCE,
        target_selector_json={},
    )
    assert req.visibility_scope == VisibilityScope.TENANT_INTERNAL
    assert req.body_markdown is None


def test_annotation_create_request_text_quote():
    req = AnnotationCreateRequest(
        resource_urn="urn:dibaso:customer:12345",
        selector_type=SelectorType.TEXT_QUOTE,
        target_selector_json={"exact": "quarterly revenue", "prefix": "the "},
        body_markdown="Highlight",
    )
    assert req.selector_type == SelectorType.TEXT_QUOTE


# ── InboxItemResponse / InboxMarkReadRequest ─────────────────────────────────

def test_inbox_item_response_roundtrip():
    item = InboxItemResponse(
        inbox_id=_UUID, tenant_id=_UUID, principal_id=_UUID, event_id=_UUID,
        delivery_state=DeliveryState.PENDING,
        created_at=_NOW, updated_at=_NOW,
    )
    assert item.delivery_state == DeliveryState.PENDING


def test_inbox_mark_read_request():
    req = InboxMarkReadRequest(inbox_id=_UUID)
    assert req.inbox_id == _UUID


# ── GroupCreateRequest / ResourceLinkCreateRequest ───────────────────────────

def test_group_create_request():
    req = GroupCreateRequest(name="Reviewers", group_type="team")
    assert req.name == "Reviewers"
    assert req.visibility_scope == VisibilityScope.GROUP_SHARED


def test_resource_link_create_request():
    gid = uuid.uuid4()
    req = ResourceLinkCreateRequest(
        resource_urn="urn:dibaso:customer:1",
        group_id=gid,
        resource_kind="customer",
        visibility_scope=VisibilityScope.GROUP_SHARED,
    )
    assert req.resource_kind == "customer"


# ── NotificationEventResponse ───────────────────────────────────────────────

def test_notification_event_response():
    resp = NotificationEventResponse(
        event_id=_UUID, tenant_id=_UUID,
        type="collab.comment.created",
        source="core_api",
        resource_urn="urn:dibaso:customer:1",
        time=_NOW,
    )
    assert resp.type == "collab.comment.created"
