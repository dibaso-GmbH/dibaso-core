"""Pydantic request/response DTOs for the workflow API surface."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class WorkflowDefinitionCreateRequest(BaseModel):
    slug: str
    version: str
    definition_yaml: str
    source_kind: Literal["CORE", "EXTENSION", "TENANT"] = "CORE"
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


class TaskApproveRequest(BaseModel):
    reason: str | None = None
    evidence_ref: str | None = None


class TaskRejectRequest(BaseModel):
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


class TaskCallbackRequest(BaseModel):
    """Robot callback resuming a WAITING_CALLBACK task; ``sequence_token`` must match the dispatch token."""

    sequence_token: str
    kind: str = "result"
    output_json: dict | None = None
    error_json: dict | None = None
    actor: str | None = None
    signature: str | None = None
    override: bool = False
