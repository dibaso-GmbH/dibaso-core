"""Workflow run/task status enums and their metadata (terminality, outcome, badge colour, i18n key).

The single source of status strings: SQL, UI and scheduler derive their status sets from here.
"""

from dataclasses import dataclass
from enum import StrEnum


class WorkflowRunStatus(StrEnum):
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
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    WAITING_INPUT = "WAITING_INPUT"
    WAITING_CALLBACK = "WAITING_CALLBACK"
    RETRY_WAIT = "RETRY_WAIT"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMED_OUT = "TIMED_OUT"
    CANCELED = "CANCELED"
    ABORTED = "ABORTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ActorKind(StrEnum):
    HUMAN = "HUMAN"
    AGENT = "AGENT"
    ROBOT = "ROBOT"
    SYSTEM = "SYSTEM"


class TriggerKind(StrEnum):
    MANUAL = "MANUAL"
    CRON = "CRON"
    INTERVAL = "INTERVAL"
    EVENT = "EVENT"
    API = "API"


class AssigneeKind(StrEnum):
    PRINCIPAL = "PRINCIPAL"
    GROUP = "GROUP"
    ROLE = "ROLE"
    SERVICE = "SERVICE"


class SourceKind(StrEnum):
    CORE = "CORE"
    EXTENSION = "EXTENSION"
    TENANT = "TENANT"
    PLATFORM = "PLATFORM"


class StatusOutcome(StrEnum):
    """SUCCESS/FAILURE are terminal; PENDING is undecided (waits, retries); RUNNING is executing now."""

    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    PENDING = "PENDING"
    RUNNING = "RUNNING"


@dataclass(frozen=True, slots=True)
class StatusMeta:
    outcome: StatusOutcome
    is_terminal: bool
    color: str
    i18n_key: str


_META = {
    "QUEUED": (StatusOutcome.PENDING, False, "#6b7280"),
    "RUNNING": (StatusOutcome.RUNNING, False, "#2563eb"),
    "WAITING_APPROVAL": (StatusOutcome.PENDING, False, "#d97706"),
    "WAITING_INPUT": (StatusOutcome.PENDING, False, "#d97706"),
    "WAITING_CALLBACK": (StatusOutcome.PENDING, False, "#0ea5e9"),
    "RETRY_WAIT": (StatusOutcome.PENDING, False, "#f59e0b"),
    "COMPLETED": (StatusOutcome.SUCCESS, True, "#16a34a"),
    "APPROVED": (StatusOutcome.SUCCESS, True, "#16a34a"),
    "REJECTED": (StatusOutcome.FAILURE, True, "#dc2626"),
    "FAILED": (StatusOutcome.FAILURE, True, "#dc2626"),
    "TIMED_OUT": (StatusOutcome.FAILURE, True, "#dc2626"),
    "CANCELED": (StatusOutcome.FAILURE, True, "#6b7280"),
    "ABORTED": (StatusOutcome.FAILURE, True, "#7f1d1d"),
}

WORKFLOW_RUN_STATUS_META: dict[WorkflowRunStatus, StatusMeta] = {
    s: StatusMeta(*_META[s], f"ui.workflow.status.{s}") for s in WorkflowRunStatus
}
TASK_STATUS_META: dict[TaskStatus, StatusMeta] = {
    s: StatusMeta(*_META[s], f"ui.workflow.status.{s}") for s in TaskStatus
}

TERMINAL_RUN_STATUSES = frozenset(s for s, m in WORKFLOW_RUN_STATUS_META.items() if m.is_terminal)
ACTIVE_RUN_STATUSES = frozenset(WorkflowRunStatus) - TERMINAL_RUN_STATUSES
TERMINAL_TASK_STATUSES = frozenset(s for s, m in TASK_STATUS_META.items() if m.is_terminal)
ACTIVE_TASK_STATUSES = frozenset(TaskStatus) - TERMINAL_TASK_STATUSES
PENDING_TASK_STATUSES = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.PENDING
)
SUCCESSFUL_TASK_STATUSES = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.SUCCESS
)
FAILED_TASK_STATUSES = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.FAILURE
)


def derive_task_outcome(status: TaskStatus | str, error_code: str | None) -> StatusOutcome:
    """Outcome of a task: undecided while not terminal, else FAILURE whenever ``error_code`` is set."""
    meta = TASK_STATUS_META[TaskStatus(status)]
    if meta.is_terminal and error_code:
        return StatusOutcome.FAILURE
    return meta.outcome
