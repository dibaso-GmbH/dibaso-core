"""CloudEvents-inspired platform event envelope.

``EventEnvelope`` is the normalised event shape shared across collaboration,
workers, extension activation, and gateway subsystems.  It carries no
subsystem-specific fields — those belong in the ``data`` dict or in typed
wrappers defined by the consuming library (e.g. ``dibaso_collaboration``).
"""

from __future__ import annotations


import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field

from dibaso_common.eventing.categories import EventCategory


class EventEnvelope(BaseModel):
    """Immutable platform event envelope."""

    model_config = ConfigDict(frozen=True)

    event_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    type: str
    source: str
    category: EventCategory
    subject: str | None = None
    resource_urn: str | None = None
    tenant_id: uuid.UUID
    visibility_scope: str | None = None
    actor_principal_id: uuid.UUID | None = None
    data: dict = Field(default_factory=dict)
    occurred_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )
    trace_id: str | None = None
    request_id: str | None = None


def build_envelope(
    *,
    type: str,
    source: str,
    category: EventCategory,
    tenant_id: uuid.UUID,
    resource_urn: str | None = None,
    actor_principal_id: uuid.UUID | None = None,
    data: dict | None = None,
    visibility_scope: str | None = None,
    subject: str | None = None,
    trace_id: str | None = None,
    request_id: str | None = None,
) -> EventEnvelope:
    """Convenience factory for creating an envelope from keyword args."""
    return EventEnvelope(
        type=type,
        source=source,
        category=category,
        tenant_id=tenant_id,
        resource_urn=resource_urn,
        actor_principal_id=actor_principal_id,
        data=data or {},
        visibility_scope=visibility_scope,
        subject=subject,
        trace_id=trace_id,
        request_id=request_id,
    )


def serialize_envelope(envelope: EventEnvelope) -> str:
    """Serialize an envelope to a JSON string (Pydantic v2)."""
    return envelope.model_dump_json()


def deserialize_envelope(raw: str | bytes) -> EventEnvelope:
    """Deserialize a JSON string back into an EventEnvelope."""
    return EventEnvelope.model_validate_json(raw)
