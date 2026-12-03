"""Job worker contract definitions.

This module defines the job types, lifecycle, and dispatch interface
for the job_worker service. Other services (core_api, agent_api) can
import these types to dispatch jobs without depending on the worker
implementation.

Implementation status: contract types — consumed by core_api and collaboration_jobs.
"""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Job lifecycle
# ---------------------------------------------------------------------------


class JobStatus(str, enum.Enum):
    """Lifecycle states for a dispatched job."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    CANCELLED = "cancelled"


# ---------------------------------------------------------------------------
# Job type registry
# ---------------------------------------------------------------------------


class JobType(str, enum.Enum):
    """Known job types the worker can process.

    New job types should be added here and documented in README.md.
    """

    # Heartbeat / health (already implemented)
    HEARTBEAT = "heartbeat"

    # Collaboration foundation (see 006_collaboration_foundation_implementation)
    COLLAB_FAN_OUT = "collab.fan_out"
    COLLAB_INBOX_DELIVER = "collab.inbox_deliver"
    COLLAB_PUSH_DELIVER = "collab.push_deliver"
    COLLAB_CLEANUP = "collab.cleanup"

    # Generic / future
    REPORT_GENERATE = "report.generate"
    EXTENSION_ACTIVATE = "extension.activate"


# ---------------------------------------------------------------------------
# Job envelope
# ---------------------------------------------------------------------------


class JobRequest(BaseModel):
    """Envelope for dispatching a job to the worker.

    Dispatch mechanism (future): Postgres LISTEN/NOTIFY, polling a
    ``platform.job_queue`` table, or an in-process asyncio queue.
    The exact mechanism will be chosen during implementation.
    """

    job_id: UUID
    job_type: JobType
    tenant_id: UUID
    payload: dict[str, Any] = Field(default_factory=dict)
    dispatched_at: datetime = Field(default_factory=datetime.utcnow)
    priority: int = Field(default=0, ge=0, le=9)
    max_attempts: int = Field(default=3, ge=1)


class JobResult(BaseModel):
    """Result returned after a job completes or fails."""

    job_id: UUID
    status: JobStatus
    result: dict[str, Any] | None = None
    error_message: str | None = None
    completed_at: datetime | None = None
    attempt: int = 1


# ---------------------------------------------------------------------------
# Convenience exports
# ---------------------------------------------------------------------------

__all__ = [
    "JobStatus",
    "JobType",
    "JobRequest",
    "JobResult",
]
