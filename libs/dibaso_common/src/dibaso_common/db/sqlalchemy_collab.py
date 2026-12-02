"""SQLAlchemy Core table definitions for the Collaboration Foundation.

These tables mirror the DDL in Alembic migration 0003 and share the
``metadata`` object from ``sqlalchemy_core.py`` so the introspection
pipeline sees them alongside framework tables.
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy import Column, DateTime, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

from dibaso_common.db.sqlalchemy_core import (
    _CREATED_AT,
    _PK_UUID,
    _STATUS,
    _TENANT_ID,
    _UPDATED_AT,
    _info,
    metadata,
)

# ── platform.principal_party_link ────────────────────────────────────────────

principal_party_link = Table(
    "principal_party_link",
    metadata,
    Column(
        "principal_id", UUID(as_uuid=True), primary_key=True, info=_PK_UUID("Principal identity")
    ),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_info("Business-party identity")),
    Column(
        "link_type",
        Text,
        nullable=False,
        info=_info("Link type (employee, contractor, partner, …)"),
    ),
    Column(
        "login_allowed",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_info("Whether login is enabled"),
    ),
    Column(
        "active_from",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Start of validity window"),
    ),
    Column(
        "active_to", DateTime(timezone=True), nullable=True, info=_info("End of validity window")
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="platform",
)

# ── collab.group ─────────────────────────────────────────────────────────────

collab_group = Table(
    "group",
    metadata,
    Column(
        "group_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Group identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("group_type", Text, nullable=False, info=_info("Group type (project, team, ad_hoc, …)")),
    Column("name", Text, nullable=False, info=_info("Human-readable group name")),
    Column(
        "system_managed",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_info("Whether the group is system-managed"),
    ),
    Column(
        "context_entity_type",
        Text,
        nullable=True,
        info=_info("Optional entity type this group is scoped to"),
    ),
    Column(
        "context_entity_id",
        Text,
        nullable=True,
        info=_info("Optional entity ID this group is scoped to"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="GROUP_SHARED",
        info=_info("Visibility scope for group content"),
    ),
    Column(
        "created_by",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Principal who created the group"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="collab",
)

# ── collab.group_membership ──────────────────────────────────────────────────

collab_group_membership = Table(
    "group_membership",
    metadata,
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        primary_key=True,
        info=_info("Reference to the group"),
    ),
    Column(
        "principal_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_info("Member principal identity"),
    ),
    Column(
        "role_in_group",
        Text,
        nullable=False,
        server_default="member",
        info=_info("Role within the group (owner, admin, member)"),
    ),
    Column("active_from", DateTime(timezone=True), nullable=True, info=_info("Membership start")),
    Column("active_to", DateTime(timezone=True), nullable=True, info=_info("Membership end")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="collab",
)

# ── collab.resource_link ─────────────────────────────────────────────────────

collab_resource_link = Table(
    "resource_link",
    metadata,
    Column("resource_urn", Text, primary_key=True, info=_info("Canonical resource URN")),
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        primary_key=True,
        info=_info("Group this resource is linked to"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "resource_kind",
        Text,
        nullable=False,
        info=_info("Resource kind (entity, document, artifact, …)"),
    ),
    Column("entity_type", Text, nullable=True, info=_info("Optional entity type")),
    Column("entity_id", Text, nullable=True, info=_info("Optional entity ID")),
    Column(
        "visibility_scope", Text, nullable=False, info=_info("Visibility scope for this resource")
    ),
    Column(
        "owner_principal_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Resource owner principal"),
    ),
    Column(
        "metadata_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_info("Arbitrary metadata"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    sa.UniqueConstraint(
        "resource_urn", "tenant_id", "group_id", name="uq_resource_link_urn_tenant_group"
    ),
    schema="collab",
)

# ── collab.thread ────────────────────────────────────────────────────────────

collab_thread = Table(
    "thread",
    metadata,
    Column(
        "thread_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Thread identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("resource_urn", Text, nullable=False, info=_info("Resource this thread is attached to")),
    Column(
        "thread_kind",
        Text,
        nullable=False,
        server_default="discussion",
        info=_info("Thread kind (discussion, review, approval)"),
    ),
    Column(
        "visibility_scope", Text, nullable=False, info=_info("Visibility scope for this thread")
    ),
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        nullable=True,
        info=_info("Optional group restriction"),
    ),
    Column(
        "status",
        Text,
        nullable=False,
        server_default="open",
        info=_STATUS("Thread status (open, resolved, closed)"),
    ),
    Column(
        "created_by",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Principal who created the thread"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="collab",
)

# ── collab.comment ───────────────────────────────────────────────────────────

collab_comment = Table(
    "comment",
    metadata,
    Column(
        "comment_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Comment identifier"),
    ),
    Column(
        "thread_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.thread.thread_id"),
        nullable=False,
        info=_info("Thread this comment belongs to"),
    ),
    Column(
        "parent_comment_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.comment.comment_id"),
        nullable=True,
        info=_info("Parent comment for nested replies"),
    ),
    Column(
        "author_principal_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("Comment author identity"),
    ),
    Column("body_markdown", Text, nullable=False, info=_info("Comment body in Markdown")),
    Column(
        "mentions_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_info("Mentioned principal IDs"),
    ),
    Column(
        "is_system_generated",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_info("Whether this comment was auto-generated"),
    ),
    Column("edited_at", DateTime(timezone=True), nullable=True, info=_info("Last edit timestamp")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="collab",
)

# ── collab.annotation ────────────────────────────────────────────────────────

collab_annotation = Table(
    "annotation",
    metadata,
    Column(
        "annotation_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Annotation identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("resource_urn", Text, nullable=False, info=_info("Resource this annotation targets")),
    Column(
        "thread_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.thread.thread_id"),
        nullable=True,
        info=_info("Optional linked thread"),
    ),
    Column(
        "author_principal_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_info("Annotation author identity"),
    ),
    Column("body_markdown", Text, nullable=True, info=_info("Annotation body")),
    Column(
        "target_selector_json",
        JSONB,
        nullable=False,
        info=_info("W3C-inspired selector describing the annotation target"),
    ),
    Column(
        "selector_type",
        Text,
        nullable=False,
        info=_info("Selector type (WHOLE_RESOURCE, TEXT_QUOTE, …)"),
    ),
    Column("state_json", JSONB, nullable=True, info=_info("Additional annotation state")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="collab",
)

# ── collab.notification_event ────────────────────────────────────────────────

collab_notification_event = Table(
    "notification_event",
    metadata,
    Column(
        "event_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Notification event identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("type", Text, nullable=False, info=_info("Event type (e.g. collab.comment.created)")),
    Column("source", Text, nullable=False, info=_info("Event source (e.g. core_api)")),
    Column("subject", Text, nullable=True, info=_info("Human-readable subject line")),
    Column("resource_urn", Text, nullable=True, info=_info("Resource this event relates to")),
    Column(
        "actor_principal_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_info("Principal who triggered the event"),
    ),
    Column(
        "data_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_info("Event data payload"),
    ),
    Column(
        "time",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_info("Event timestamp"),
    ),
    Column("trace_id", Text, nullable=True, info=_info("OpenTelemetry trace ID")),
    schema="collab",
)

# ── collab.notification_inbox ────────────────────────────────────────────────

collab_notification_inbox = Table(
    "notification_inbox",
    metadata,
    Column(
        "inbox_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Inbox row identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("principal_id", UUID(as_uuid=True), nullable=False, info=_info("Recipient principal")),
    Column(
        "event_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.notification_event.event_id"),
        nullable=False,
        info=_info("Source notification event"),
    ),
    Column(
        "delivery_state",
        Text,
        nullable=False,
        server_default="PENDING",
        info=_STATUS("Delivery state (PENDING, DELIVERED, READ, DISMISSED, FAILED)"),
    ),
    Column("read_at", DateTime(timezone=True), nullable=True, info=_info("Timestamp when read")),
    Column(
        "dismissed_at",
        DateTime(timezone=True),
        nullable=True,
        info=_info("Timestamp when dismissed"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    Column(
        "updated_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_UPDATED_AT(),
    ),
    schema="collab",
)

# ── collab.notification_delivery_attempt ─────────────────────────────────────

collab_notification_delivery_attempt = Table(
    "notification_delivery_attempt",
    metadata,
    Column(
        "delivery_attempt_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_PK_UUID("Delivery attempt identifier"),
    ),
    Column(
        "inbox_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.notification_inbox.inbox_id"),
        nullable=False,
        info=_info("Inbox row this attempt belongs to"),
    ),
    Column("channel", Text, nullable=False, info=_info("Delivery channel (push, email, sms)")),
    Column("status", Text, nullable=False, info=_STATUS("Delivery status (sent, failed, bounced)")),
    Column(
        "provider_response_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_info("Provider response payload"),
    ),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="collab",
)
