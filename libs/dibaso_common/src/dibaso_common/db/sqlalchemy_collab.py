"""SQLAlchemy Core table definitions for the Collaboration Foundation.

These tables mirror the DDL in Alembic migration 0003 and share the
``metadata`` object from ``sqlalchemy_core.py`` so the introspection
pipeline sees them alongside framework tables.
"""

import sqlalchemy as sa
from sqlalchemy import Column, DateTime, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

from dibaso_common.db.sqlalchemy_core import (
    _CONF,
    _CREATED_AT,
    _INT,
    _PII,
    _STATUS,
    _TENANT_ID,
    _UPDATED_AT,
    metadata,
)

principal_party_link = Table(
    "principal_party_link",
    metadata,
    Column("principal_id", UUID(as_uuid=True), primary_key=True, info=_PII("Principal identity")),
    Column("party_id", UUID(as_uuid=True), nullable=False, info=_PII("Business-party identity")),
    Column(
        "link_type",
        Text,
        nullable=False,
        info=_PII("Link type (employee, contractor, partner, …)"),
    ),
    Column(
        "login_allowed",
        sa.Boolean,
        nullable=False,
        server_default="true",
        info=_INT("Whether login is enabled"),
    ),
    Column(
        "active_from",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Start of validity window"),
    ),
    Column(
        "active_to", DateTime(timezone=True), nullable=True, info=_INT("End of validity window")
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


collab_group = Table(
    "group",
    metadata,
    Column(
        "group_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Group identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("group_type", Text, nullable=False, info=_INT("Group type (project, team, ad_hoc, …)")),
    Column("name", Text, nullable=False, info=_CONF("Human-readable group name")),
    Column(
        "system_managed",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_INT("Whether the group is system-managed"),
    ),
    Column(
        "context_entity_type",
        Text,
        nullable=True,
        info=_INT("Optional entity type this group is scoped to"),
    ),
    Column(
        "context_entity_id",
        Text,
        nullable=True,
        info=_INT("Optional entity ID this group is scoped to"),
    ),
    Column(
        "visibility_scope",
        Text,
        nullable=False,
        server_default="GROUP_SHARED",
        info=_INT("Visibility scope for group content"),
    ),
    Column(
        "created_by",
        UUID(as_uuid=True),
        nullable=True,
        info=_PII("Principal who created the group"),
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


collab_group_membership = Table(
    "group_membership",
    metadata,
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        primary_key=True,
        info=_INT("Reference to the group"),
    ),
    Column(
        "principal_id",
        UUID(as_uuid=True),
        primary_key=True,
        info=_PII("Member principal identity"),
    ),
    Column(
        "role_in_group",
        Text,
        nullable=False,
        server_default="member",
        info=_INT("Role within the group (owner, admin, member)"),
    ),
    Column("active_from", DateTime(timezone=True), nullable=True, info=_INT("Membership start")),
    Column("active_to", DateTime(timezone=True), nullable=True, info=_INT("Membership end")),
    Column(
        "created_at",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_CREATED_AT(),
    ),
    schema="collab",
)


collab_resource_link = Table(
    "resource_link",
    metadata,
    Column("resource_urn", Text, primary_key=True, info=_INT("Canonical resource URN")),
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        primary_key=True,
        info=_INT("Group this resource is linked to"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column(
        "resource_kind",
        Text,
        nullable=False,
        info=_INT("Resource kind (entity, document, artifact, …)"),
    ),
    Column("entity_type", Text, nullable=True, info=_INT("Optional entity type")),
    Column("entity_id", Text, nullable=True, info=_INT("Optional entity ID")),
    Column(
        "visibility_scope", Text, nullable=False, info=_INT("Visibility scope for this resource")
    ),
    Column(
        "owner_principal_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_PII("Resource owner principal"),
    ),
    Column(
        "metadata_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_CONF("Arbitrary metadata"),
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


collab_thread = Table(
    "thread",
    metadata,
    Column(
        "thread_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Thread identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("resource_urn", Text, nullable=False, info=_INT("Resource this thread is attached to")),
    Column(
        "thread_kind",
        Text,
        nullable=False,
        server_default="discussion",
        info=_INT("Thread kind (discussion, review, approval)"),
    ),
    Column("visibility_scope", Text, nullable=False, info=_INT("Visibility scope for this thread")),
    Column(
        "group_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.group.group_id"),
        nullable=True,
        info=_INT("Optional group restriction"),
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
        info=_PII("Principal who created the thread"),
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


collab_comment = Table(
    "comment",
    metadata,
    Column(
        "comment_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Comment identifier"),
    ),
    Column(
        "thread_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.thread.thread_id"),
        nullable=False,
        info=_INT("Thread this comment belongs to"),
    ),
    Column(
        "parent_comment_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.comment.comment_id"),
        nullable=True,
        info=_INT("Parent comment for nested replies"),
    ),
    Column(
        "author_principal_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_PII("Comment author identity"),
    ),
    Column("body_markdown", Text, nullable=False, info=_CONF("Comment body in Markdown")),
    Column(
        "mentions_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'[]'::jsonb"),
        info=_PII("Mentioned principal IDs"),
    ),
    Column(
        "is_system_generated",
        sa.Boolean,
        nullable=False,
        server_default="false",
        info=_INT("Whether this comment was auto-generated"),
    ),
    Column("edited_at", DateTime(timezone=True), nullable=True, info=_INT("Last edit timestamp")),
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


collab_annotation = Table(
    "annotation",
    metadata,
    Column(
        "annotation_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Annotation identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("resource_urn", Text, nullable=False, info=_INT("Resource this annotation targets")),
    Column(
        "thread_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.thread.thread_id"),
        nullable=True,
        info=_INT("Optional linked thread"),
    ),
    Column(
        "author_principal_id",
        UUID(as_uuid=True),
        nullable=False,
        info=_PII("Annotation author identity"),
    ),
    Column("body_markdown", Text, nullable=True, info=_CONF("Annotation body")),
    Column(
        "target_selector_json",
        JSONB,
        nullable=False,
        info=_CONF("W3C-inspired selector describing the annotation target"),
    ),
    Column(
        "selector_type",
        Text,
        nullable=False,
        info=_INT("Selector type (WHOLE_RESOURCE, TEXT_QUOTE, …)"),
    ),
    Column("state_json", JSONB, nullable=True, info=_CONF("Additional annotation state")),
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


collab_notification_event = Table(
    "notification_event",
    metadata,
    Column(
        "event_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Notification event identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("type", Text, nullable=False, info=_INT("Event type (e.g. collab.comment.created)")),
    Column("source", Text, nullable=False, info=_INT("Event source (e.g. core_api)")),
    Column("subject", Text, nullable=True, info=_CONF("Human-readable subject line")),
    Column("resource_urn", Text, nullable=True, info=_INT("Resource this event relates to")),
    Column(
        "actor_principal_id",
        UUID(as_uuid=True),
        nullable=True,
        info=_PII("Principal who triggered the event"),
    ),
    Column(
        "data_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_CONF("Event data payload"),
    ),
    Column(
        "time",
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        info=_INT("Event timestamp"),
    ),
    Column("trace_id", Text, nullable=True, info=_INT("OpenTelemetry trace ID")),
    Column(
        "fanned_out_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Timestamp when the job worker fanned the event out to inboxes"),
    ),
    schema="collab",
)


collab_notification_inbox = Table(
    "notification_inbox",
    metadata,
    Column(
        "inbox_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Inbox row identifier"),
    ),
    Column("tenant_id", UUID(as_uuid=True), nullable=False, info=_TENANT_ID()),
    Column("principal_id", UUID(as_uuid=True), nullable=False, info=_PII("Recipient principal")),
    Column(
        "event_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.notification_event.event_id"),
        nullable=False,
        info=_INT("Source notification event"),
    ),
    Column(
        "delivery_state",
        Text,
        nullable=False,
        server_default="PENDING",
        info=_STATUS("Delivery state (PENDING, DELIVERED, READ, DISMISSED, FAILED)"),
    ),
    Column("read_at", DateTime(timezone=True), nullable=True, info=_INT("Timestamp when read")),
    Column(
        "dismissed_at",
        DateTime(timezone=True),
        nullable=True,
        info=_INT("Timestamp when dismissed"),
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
        "tenant_id", "principal_id", "event_id", name="notification_inbox_recipient_event_key"
    ),
    schema="collab",
)


collab_notification_delivery_attempt = Table(
    "notification_delivery_attempt",
    metadata,
    Column(
        "delivery_attempt_id",
        UUID(as_uuid=True),
        primary_key=True,
        server_default=sa.text("gen_random_uuid()"),
        info=_INT("Delivery attempt identifier"),
    ),
    Column(
        "inbox_id",
        UUID(as_uuid=True),
        sa.ForeignKey("collab.notification_inbox.inbox_id"),
        nullable=False,
        info=_INT("Inbox row this attempt belongs to"),
    ),
    Column("channel", Text, nullable=False, info=_INT("Delivery channel (push, email, sms)")),
    Column("status", Text, nullable=False, info=_STATUS("Delivery status (sent, failed, bounced)")),
    Column(
        "provider_response_json",
        JSONB,
        nullable=False,
        server_default=sa.text("'{}'::jsonb"),
        info=_CONF("Provider response payload"),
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
