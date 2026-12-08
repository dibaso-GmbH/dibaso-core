"""Unit tests for dibaso_collaboration.events."""

from __future__ import annotations

import uuid

from dibaso_collaboration.events import (
    annotation_created_event,
    build_collab_event,
    comment_created_event,
    inbox_delivered_event,
    mention_event,
    thread_created_event,
)
from dibaso_common.eventing import EventCategory, EventEnvelope

_TENANT = uuid.uuid4()
_ACTOR = uuid.uuid4()
_URN = "urn:dibaso:customer:12345"


def test_build_collab_event_category():
    env = build_collab_event(type="collab.test", tenant_id=_TENANT)
    assert isinstance(env, EventEnvelope)
    assert env.category == EventCategory.COLLABORATION
    assert env.type == "collab.test"
    assert env.source == "core_api"
    assert env.tenant_id == _TENANT


def test_build_collab_event_optional_fields():
    env = build_collab_event(
        type="collab.test",
        tenant_id=_TENANT,
        resource_urn=_URN,
        actor_principal_id=_ACTOR,
        data={"key": "value"},
        subject="Test subject",
        visibility_scope="TENANT_INTERNAL",
        trace_id="abc-123",
    )
    assert env.resource_urn == _URN
    assert env.actor_principal_id == _ACTOR
    assert env.data == {"key": "value"}
    assert env.subject == "Test subject"
    assert env.visibility_scope == "TENANT_INTERNAL"
    assert env.trace_id == "abc-123"


def test_thread_created_event():
    tid = uuid.uuid4()
    env = thread_created_event(tenant_id=_TENANT, thread_id=tid, resource_urn=_URN, actor=_ACTOR)
    assert env.type == "collab.thread.created"
    assert env.data["thread_id"] == str(tid)
    assert env.actor_principal_id == _ACTOR
    assert env.subject == "notification.collab.thread_created"


def test_comment_created_event_with_mentions():
    tid = uuid.uuid4()
    cid = uuid.uuid4()
    m1, m2 = uuid.uuid4(), uuid.uuid4()
    env = comment_created_event(
        tenant_id=_TENANT,
        thread_id=tid,
        comment_id=cid,
        resource_urn=_URN,
        actor=_ACTOR,
        mentions=[m1, m2],
    )
    assert env.type == "collab.comment.created"
    assert env.data["comment_id"] == str(cid)
    assert len(env.data["mentions"]) == 2


def test_comment_created_event_no_mentions():
    tid = uuid.uuid4()
    cid = uuid.uuid4()
    env = comment_created_event(
        tenant_id=_TENANT,
        thread_id=tid,
        comment_id=cid,
        resource_urn=_URN,
    )
    assert env.data["mentions"] == []


def test_annotation_created_event():
    aid = uuid.uuid4()
    env = annotation_created_event(tenant_id=_TENANT, annotation_id=aid, resource_urn=_URN)
    assert env.type == "collab.annotation.created"
    assert env.data["annotation_id"] == str(aid)


def test_inbox_delivered_event():
    iid = uuid.uuid4()
    pid = uuid.uuid4()
    eid = uuid.uuid4()
    env = inbox_delivered_event(tenant_id=_TENANT, inbox_id=iid, principal_id=pid, event_id=eid)
    assert env.type == "collab.inbox.delivered"
    assert env.data["inbox_id"] == str(iid)
    assert env.data["principal_id"] == str(pid)


def test_mention_event():
    mentioned = uuid.uuid4()
    tid = uuid.uuid4()
    cid = uuid.uuid4()
    env = mention_event(
        tenant_id=_TENANT,
        mentioned_principal_id=mentioned,
        thread_id=tid,
        comment_id=cid,
        resource_urn=_URN,
        actor=_ACTOR,
    )
    assert env.type == "collab.mention"
    assert env.data["mentioned_principal_id"] == str(mentioned)
    assert "mentioned" in env.subject.lower() or _URN in env.subject
