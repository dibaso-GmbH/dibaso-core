from __future__ import annotations
"""Pydantic request/response DTOs for the workflow API surface."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


# ── Definitions ──────────────────────────────────────────────────────────────

class WorkflowDefinitionCreateRequest(BaseModel):
    slug: str
    version: str
    definition_yaml: str
    source_kind: str = "CORE"
    source_ref: str | None = None
    schedule_json: dict | None = None
    enabled: bool = True


class WorkflowDefinitionResponse(BaseModel):
    workflow_id: uuid.UUID
    slug: str
    version: str
    version_ordinal: int
    enabled: bool
    definition_hash: str
    source_kind: str
    schedule_json: dict | None = None
    created_at: datetime
    created_by: str


# ── Runs ─────────────────────────────────────────────────────────────────────

class WorkflowRunStartRequest(BaseModel):
    input_json: dict | None = None
    trigger_kind: str = "MANUAL"
    primary_resource_urn: str | None = None
    idempotency_key: str | None = None


class WorkflowRunResponse(BaseModel):
    run_id: uuid.UUID
    workflow_id: uuid.UUID
    slug: str
    version: str
    status: str
    started_at: datetime | None = None
    ended_at: datetime | None = None
    trigger_kind: str
    collab_thread_id: uuid.UUID | None = None
    primary_resource_urn: str | None = None
    run_revision: int = 1


# ── Tasks ────────────────────────────────────────────────────────────────────

class TaskInstanceResponse(BaseModel):
    task_id: uuid.UUID
    run_id: uuid.UUID
    node_key: str
    status: str
    actor_kind: str
    assignee_kind: str | None = None
    assignee_ref: str | None = None
    priority: int = 0
    attempt: int = 0
    started_at: datetime | None = None
    ended_at: datetime | None = None


class TaskApproveRequest(BaseModel):
    reason: str | None = None
    evidence_ref: str | None = None


class TaskSubmitRequest(BaseModel):
    output_json: dict = Field(default_factory=dict)


class RunRewindRequest(BaseModel):
    from_node_key: str
    mode: str = "reset_downstream"
    reason: str | None = None


class TaskRetryRequest(BaseModel):
    pass
