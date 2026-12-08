"""Collaboration-specific event wrappers around the platform EventEnvelope."""

from __future__ import annotations

import uuid

from dibaso_common.eventing import EventCategory, EventEnvelope, build_envelope


def build_collab_event(
    *,
    type: str,
    tenant_id: uuid.UUID,
    resource_urn: str | None = None,
    actor_principal_id: uuid.UUID | None = None,
    data: dict | None = None,
    subject: str | None = None,
    visibility_scope: str | None = None,
    trace_id: str | None = None,
    request_id: str | None = None,
) -> EventEnvelope:
    """Build a collaboration event envelope."""
    return build_envelope(
        type=type,
        source="core_api",
        category=EventCategory.COLLABORATION,
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor_principal_id,
        data=data,
        visibility_scope=visibility_scope,
        subject=subject,
        trace_id=trace_id,
        request_id=request_id,
    )


# ── Typed event builders ─────────────────────────────────────────────────────


def thread_created_event(
    *,
    tenant_id: uuid.UUID,
    thread_id: uuid.UUID,
    resource_urn: str,
    actor: uuid.UUID | None = None,
    trace_id: str | None = None,
) -> EventEnvelope:
    return build_collab_event(
        type="collab.thread.created",
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor,
        data={"thread_id": str(thread_id)},
        subject="notification.collab.thread_created",
        trace_id=trace_id,
    )


def comment_created_event(
    *,
    tenant_id: uuid.UUID,
    thread_id: uuid.UUID,
    comment_id: uuid.UUID,
    resource_urn: str,
    actor: uuid.UUID | None = None,
    mentions: list[uuid.UUID] | None = None,
    trace_id: str | None = None,
) -> EventEnvelope:
    return build_collab_event(
        type="collab.comment.created",
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor,
        data={
            "thread_id": str(thread_id),
            "comment_id": str(comment_id),
            "mentions": [str(m) for m in (mentions or [])],
        },
        subject="notification.collab.comment_created",
        trace_id=trace_id,
    )


def annotation_created_event(
    *,
    tenant_id: uuid.UUID,
    annotation_id: uuid.UUID,
    resource_urn: str,
    actor: uuid.UUID | None = None,
    trace_id: str | None = None,
) -> EventEnvelope:
    return build_collab_event(
        type="collab.annotation.created",
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor,
        data={"annotation_id": str(annotation_id)},
        subject="notification.collab.annotation_created",
        trace_id=trace_id,
    )


def inbox_delivered_event(
    *,
    tenant_id: uuid.UUID,
    inbox_id: uuid.UUID,
    principal_id: uuid.UUID,
    event_id: uuid.UUID,
    trace_id: str | None = None,
) -> EventEnvelope:
    return build_collab_event(
        type="collab.inbox.delivered",
        tenant_id=tenant_id,
        actor_principal_id=None,
        data={
            "inbox_id": str(inbox_id),
            "principal_id": str(principal_id),
            "event_id": str(event_id),
        },
        trace_id=trace_id,
    )


def mention_event(
    *,
    tenant_id: uuid.UUID,
    mentioned_principal_id: uuid.UUID,
    thread_id: uuid.UUID,
    comment_id: uuid.UUID,
    resource_urn: str,
    actor: uuid.UUID | None = None,
    trace_id: str | None = None,
) -> EventEnvelope:
    return build_collab_event(
        type="collab.mention",
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor,
        data={
            "mentioned_principal_id": str(mentioned_principal_id),
            "thread_id": str(thread_id),
            "comment_id": str(comment_id),
        },
        subject=f"You were mentioned in {resource_urn}",
        trace_id=trace_id,
    )
