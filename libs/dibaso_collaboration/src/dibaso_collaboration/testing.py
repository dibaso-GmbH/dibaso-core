"""Test helpers and factories for collaboration fixtures."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class CollaborationTestContext:
    """Convenience context for collaboration tests."""
    tenant_id: uuid.UUID = field(default_factory=uuid.uuid4)
    principal_id: uuid.UUID = field(default_factory=uuid.uuid4)
    principal_type: str = "HUMAN"


def make_thread(**overrides: Any) -> dict:
    defaults = {
        "thread_id": str(uuid.uuid4()),
        "tenant_id": str(uuid.uuid4()),
        "resource_urn": "urn:dibaso:mdm:customer:test-1",
        "thread_kind": "discussion",
        "visibility_scope": "TENANT_INTERNAL",
        "group_id": None,
        "status": "open",
        "created_by": str(uuid.uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    defaults.update(overrides)
    return defaults


def make_comment(**overrides: Any) -> dict:
    defaults = {
        "comment_id": str(uuid.uuid4()),
        "thread_id": str(uuid.uuid4()),
        "parent_comment_id": None,
        "author_principal_id": str(uuid.uuid4()),
        "body_markdown": "Test comment body",
        "mentions_json": [],
        "is_system_generated": False,
        "edited_at": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    defaults.update(overrides)
    return defaults


def make_annotation(**overrides: Any) -> dict:
    defaults = {
        "annotation_id": str(uuid.uuid4()),
        "tenant_id": str(uuid.uuid4()),
        "resource_urn": "urn:dibaso:mdm:customer:test-1",
        "thread_id": None,
        "author_principal_id": str(uuid.uuid4()),
        "body_markdown": "Test annotation",
        "target_selector_json": {"exact": "some text"},
        "selector_type": "TEXT_QUOTE",
        "state_json": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    defaults.update(overrides)
    return defaults


def make_inbox_item(**overrides: Any) -> dict:
    defaults = {
        "inbox_id": str(uuid.uuid4()),
        "tenant_id": str(uuid.uuid4()),
        "principal_id": str(uuid.uuid4()),
        "event_id": str(uuid.uuid4()),
        "delivery_state": "PENDING",
        "read_at": None,
        "dismissed_at": None,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    defaults.update(overrides)
    return defaults
