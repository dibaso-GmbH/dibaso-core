"""Status enums and actor kinds for the workflow module."""
from __future__ import annotations

from enum import StrEnum


class WorkflowRunStatus(StrEnum):
    """Lifecycle status of a workflow run."""

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    WAITING_INPUT = "WAITING_INPUT"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMED_OUT = "TIMED_OUT"
    CANCELED = "CANCELED"
    ABORTED = "ABORTED"


class TaskStatus(StrEnum):
    """Lifecycle status of a task instance."""

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    WAITING_INPUT = "WAITING_INPUT"
    RETRY_WAIT = "RETRY_WAIT"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMED_OUT = "TIMED_OUT"
    CANCELED = "CANCELED"
    ABORTED = "ABORTED"
    APPROVED = "APPROVED"


class ActorKind(StrEnum):
    """Who performs a task."""

    HUMAN = "HUMAN"
    AGENT = "AGENT"
    ROBOT = "ROBOT"
    SYSTEM = "SYSTEM"


class TriggerKind(StrEnum):
    """How a workflow run was triggered."""

    MANUAL = "MANUAL"
    CRON = "CRON"
    INTERVAL = "INTERVAL"
    EVENT = "EVENT"
    API = "API"


class AssigneeKind(StrEnum):
    """How a task assignee is resolved."""

    PRINCIPAL = "PRINCIPAL"
    GROUP = "GROUP"
    ROLE = "ROLE"
    SERVICE = "SERVICE"


class SourceKind(StrEnum):
    """Origin of a workflow definition."""

    CORE = "CORE"
    EXTENSION = "EXTENSION"
    TENANT = "TENANT"
