"""Unit tests for dibaso_common.eventing (EventEnvelope + EventCategory)."""

from __future__ import annotations

import json
import uuid

import pytest
from dibaso_common.eventing import (
    EventCategory,
    EventEnvelope,
    build_envelope,
    deserialize_envelope,
    serialize_envelope,
)
from pydantic import ValidationError

_TENANT = uuid.uuid4()
_ACTOR = uuid.uuid4()


# --- EventCategory ---------------------------------------------------------


def test_event_category_values():
    expected = {
        "collaboration",
        "approval",
        "extension",
        "worker",
        "gateway",
        "security",
        "system",
        "workflow",
    }
    assert {str(c) for c in EventCategory} == expected


def test_event_category_is_str():
    assert isinstance(EventCategory.COLLABORATION, str)
    assert str(EventCategory.COLLABORATION) == "collaboration"


# --- EventEnvelope required fields -----------------------------------------


def test_envelope_required_fields():
    env = EventEnvelope(
        type="test.event",
        source="unit_test",
        category=EventCategory.SYSTEM,
        tenant_id=_TENANT,
    )
    assert isinstance(env.event_id, uuid.UUID)
    assert env.occurred_at is not None
    assert env.data == {}
    assert env.subject is None
    assert env.resource_urn is None
    assert env.visibility_scope is None
    assert env.actor_principal_id is None
    assert env.trace_id is None
    assert env.request_id is None


def test_envelope_all_fields():
    eid = uuid.uuid4()
    env = EventEnvelope(
        event_id=eid,
        type="collab.comment.created",
        source="core_api",
        category=EventCategory.COLLABORATION,
        subject="New comment on Customer 42",
        resource_urn="urn:dibaso:mdm:customer:42",
        tenant_id=_TENANT,
        visibility_scope="TENANT_INTERNAL",
        actor_principal_id=_ACTOR,
        data={"comment_id": "abc"},
        trace_id="trace-123",
        request_id="req-456",
    )
    assert env.event_id == eid
    assert env.type == "collab.comment.created"
    assert env.source == "core_api"
    assert env.category == EventCategory.COLLABORATION
    assert env.subject == "New comment on Customer 42"
    assert env.resource_urn == "urn:dibaso:mdm:customer:42"
    assert env.tenant_id == _TENANT
    assert env.visibility_scope == "TENANT_INTERNAL"
    assert env.actor_principal_id == _ACTOR
    assert env.data == {"comment_id": "abc"}
    assert env.trace_id == "trace-123"
    assert env.request_id == "req-456"


# --- missing required fields -----------------------------------------------


@pytest.mark.parametrize("missing_field", ["type", "source", "category", "tenant_id"])
def test_envelope_missing_required_field_raises(missing_field: str):
    kwargs: dict = {
        "type": "test",
        "source": "test",
        "category": EventCategory.SYSTEM,
        "tenant_id": _TENANT,
    }
    del kwargs[missing_field]
    with pytest.raises(ValidationError):
        EventEnvelope(**kwargs)


# --- frozen immutability ---------------------------------------------------


def test_envelope_is_frozen():
    env = EventEnvelope(
        type="test",
        source="test",
        category=EventCategory.SYSTEM,
        tenant_id=_TENANT,
    )
    with pytest.raises(ValidationError):
        env.type = "mutated"  # type: ignore[misc]


# --- serialization round-trip -----------------------------------------------


def test_serialization_roundtrip():
    original = EventEnvelope(
        type="ext.activated",
        source="core_api",
        category=EventCategory.EXTENSION,
        tenant_id=_TENANT,
        resource_urn="urn:dibaso:ext:activation:a1b2c3",
        actor_principal_id=_ACTOR,
        data={"ext_id": "notes"},
        trace_id="tr-1",
        request_id="rq-2",
    )
    raw = serialize_envelope(original)
    restored = deserialize_envelope(raw)
    assert restored == original


def test_serialize_envelope_json_format():
    env = EventEnvelope(
        type="worker.heartbeat",
        source="job_worker",
        category=EventCategory.WORKER,
        tenant_id=_TENANT,
    )
    raw = serialize_envelope(env)
    parsed = json.loads(raw)

    assert "event_id" in parsed
    assert "type" in parsed
    assert "source" in parsed
    assert "category" in parsed
    assert "tenant_id" in parsed
    assert "occurred_at" in parsed
    # UUID is serialised as a string
    uuid.UUID(parsed["event_id"])
    # category is a plain string, not a dict
    assert parsed["category"] == "worker"


# --- build_envelope helper --------------------------------------------------


def test_build_envelope_helper():
    env = build_envelope(
        type="security.login",
        source="core_api",
        category=EventCategory.SECURITY,
        tenant_id=_TENANT,
        actor_principal_id=_ACTOR,
        data={"ip": "127.0.0.1"},
    )
    assert isinstance(env, EventEnvelope)
    assert env.type == "security.login"
    assert env.actor_principal_id == _ACTOR
    assert env.data == {"ip": "127.0.0.1"}


def test_build_envelope_defaults():
    env = build_envelope(
        type="sys.startup",
        source="core_api",
        category=EventCategory.SYSTEM,
        tenant_id=_TENANT,
    )
    assert env.data == {}
    assert env.subject is None
    assert env.resource_urn is None
    assert env.visibility_scope is None
    assert env.actor_principal_id is None
    assert env.trace_id is None
    assert env.request_id is None


# --- invalid category -------------------------------------------------------


def test_category_not_arbitrary_string():
    with pytest.raises(ValidationError):
        EventEnvelope(
            type="test",
            source="test",
            category="not_a_real_category",  # type: ignore[arg-type]
            tenant_id=_TENANT,
        )
