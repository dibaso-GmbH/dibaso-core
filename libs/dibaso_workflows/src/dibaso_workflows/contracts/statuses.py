from __future__ import annotations

"""Status enums and actor kinds for the workflow module.

This module is the single source of truth for workflow / task status
values **and** their metadata (terminality, outcome classification,
display color, i18n key). All other modules \u2014 SQL queries, UI
components, scheduler logic \u2014 derive their constants from here so the
string ``'COMPLETED'`` (etc.) only appears in one place.

See ``_devel/130_native_vs_temporal.yaml`` \u2192 ``N0_engine_neutral_contracts``
and the user requirement that status be enum-driven, i18n-aware, and
classifiable into *successful / unsuccessful / pending*.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Outcome classification
# ---------------------------------------------------------------------------


class StatusOutcome(StrEnum):
    """Coarse classification of a run/task status for reporting and UI.

    * ``SUCCESS``  \u2014 reached a terminal state we consider positive
      (``COMPLETED``, ``APPROVED``).
    * ``FAILURE``  \u2014 reached a terminal state we consider negative
      (``FAILED``, ``TIMED_OUT``, ``CANCELED``, ``ABORTED``).
    * ``PENDING``  \u2014 not yet terminal; outcome cannot be decided. This is
      what retry/wait states report so a retry that eventually succeeds
      rolls up cleanly.
    * ``RUNNING``  \u2014 actively executing right now (subset of pending,
      reported separately so UIs can show a spinner).
    """

    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    PENDING = "PENDING"
    RUNNING = "RUNNING"


@dataclass(frozen=True, slots=True)
class StatusMeta:
    """Display + classification metadata for one status value."""

    outcome: StatusOutcome
    is_terminal: bool
    color: str  # Hex color suitable for a UI badge.
    i18n_key: str  # Look up via ``dibaso_common.locale.formatters``.


# Shared i18n namespace \u2014 run and task statuses share the same labels
# (``COMPLETED`` means the same thing in both contexts).
_I18N_PREFIX = "ui.workflow.status."


def _meta(outcome: StatusOutcome, *, terminal: bool, color: str, key: str) -> StatusMeta:
    return StatusMeta(
        outcome=outcome,
        is_terminal=terminal,
        color=color,
        i18n_key=f"{_I18N_PREFIX}{key}",
    )


WORKFLOW_RUN_STATUS_META: dict[WorkflowRunStatus, StatusMeta] = {
    WorkflowRunStatus.QUEUED: _meta(
        StatusOutcome.PENDING, terminal=False, color="#6b7280", key="QUEUED"
    ),
    WorkflowRunStatus.RUNNING: _meta(
        StatusOutcome.RUNNING, terminal=False, color="#2563eb", key="RUNNING"
    ),
    WorkflowRunStatus.WAITING_APPROVAL: _meta(
        StatusOutcome.PENDING, terminal=False, color="#d97706", key="WAITING_APPROVAL"
    ),
    WorkflowRunStatus.WAITING_INPUT: _meta(
        StatusOutcome.PENDING, terminal=False, color="#d97706", key="WAITING_INPUT"
    ),
    WorkflowRunStatus.COMPLETED: _meta(
        StatusOutcome.SUCCESS, terminal=True, color="#16a34a", key="COMPLETED"
    ),
    WorkflowRunStatus.FAILED: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#dc2626", key="FAILED"
    ),
    WorkflowRunStatus.TIMED_OUT: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#dc2626", key="TIMED_OUT"
    ),
    WorkflowRunStatus.CANCELED: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#6b7280", key="CANCELED"
    ),
    WorkflowRunStatus.ABORTED: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#7f1d1d", key="ABORTED"
    ),
}

TASK_STATUS_META: dict[TaskStatus, StatusMeta] = {
    TaskStatus.QUEUED: _meta(StatusOutcome.PENDING, terminal=False, color="#6b7280", key="QUEUED"),
    TaskStatus.RUNNING: _meta(
        StatusOutcome.RUNNING, terminal=False, color="#2563eb", key="RUNNING"
    ),
    TaskStatus.WAITING_APPROVAL: _meta(
        StatusOutcome.PENDING, terminal=False, color="#d97706", key="WAITING_APPROVAL"
    ),
    TaskStatus.WAITING_INPUT: _meta(
        StatusOutcome.PENDING, terminal=False, color="#d97706", key="WAITING_INPUT"
    ),
    TaskStatus.WAITING_CALLBACK: _meta(
        StatusOutcome.PENDING, terminal=False, color="#0ea5e9", key="WAITING_CALLBACK"
    ),
    TaskStatus.RETRY_WAIT: _meta(
        StatusOutcome.PENDING, terminal=False, color="#f59e0b", key="RETRY_WAIT"
    ),
    TaskStatus.COMPLETED: _meta(
        StatusOutcome.SUCCESS, terminal=True, color="#16a34a", key="COMPLETED"
    ),
    TaskStatus.APPROVED: _meta(
        StatusOutcome.SUCCESS, terminal=True, color="#16a34a", key="APPROVED"
    ),
    TaskStatus.REJECTED: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#dc2626", key="REJECTED"
    ),
    TaskStatus.FAILED: _meta(StatusOutcome.FAILURE, terminal=True, color="#dc2626", key="FAILED"),
    TaskStatus.TIMED_OUT: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#dc2626", key="TIMED_OUT"
    ),
    TaskStatus.CANCELED: _meta(
        StatusOutcome.FAILURE, terminal=True, color="#6b7280", key="CANCELED"
    ),
    TaskStatus.ABORTED: _meta(StatusOutcome.FAILURE, terminal=True, color="#7f1d1d", key="ABORTED"),
}


# ---------------------------------------------------------------------------
# Derived set constants (use these instead of writing string literals)
# ---------------------------------------------------------------------------

TERMINAL_RUN_STATUSES: frozenset[WorkflowRunStatus] = frozenset(
    s for s, m in WORKFLOW_RUN_STATUS_META.items() if m.is_terminal
)
ACTIVE_RUN_STATUSES: frozenset[WorkflowRunStatus] = frozenset(
    s for s, m in WORKFLOW_RUN_STATUS_META.items() if not m.is_terminal
)

TERMINAL_TASK_STATUSES: frozenset[TaskStatus] = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.is_terminal
)
ACTIVE_TASK_STATUSES: frozenset[TaskStatus] = frozenset(
    s for s, m in TASK_STATUS_META.items() if not m.is_terminal
)
# "Pending" in the outcome sense \u2014 not yet decided. Subset of active.
PENDING_TASK_STATUSES: frozenset[TaskStatus] = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.PENDING
)
SUCCESSFUL_TASK_STATUSES: frozenset[TaskStatus] = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.SUCCESS
)
FAILED_TASK_STATUSES: frozenset[TaskStatus] = frozenset(
    s for s, m in TASK_STATUS_META.items() if m.outcome == StatusOutcome.FAILURE
)


# ---------------------------------------------------------------------------
# SQL helper
# ---------------------------------------------------------------------------


def sql_status_list(statuses: Iterable[StrEnum]) -> str:
    """Render an enum set as a SQL IN-list literal: ``('A','B','C')``.

    Values come from a controlled enum and are always uppercase ASCII, so
    this is safe to inline. Sorted alphabetically for deterministic SQL
    text (helps query-plan caching and grep). Used like::

        f"... AND status NOT IN {sql_status_list(TERMINAL_RUN_STATUSES)}"
    """
    values = sorted({str(s) for s in statuses})
    if not values:
        raise ValueError("sql_status_list requires at least one status")
    inner = ",".join(f"'{v}'" for v in values)
    return f"({inner})"


# ---------------------------------------------------------------------------
# Outcome derivation
# ---------------------------------------------------------------------------


def derive_task_outcome(
    status: TaskStatus | str,
    error_code: str | None,
) -> StatusOutcome:
    """Compute the effective outcome of a task attempt.

    Rules (per user requirement linking outcome to ``error_code``):

    * Non-terminal status \u2192 the meta-declared outcome (``RUNNING`` or
      ``PENDING``). ``error_code`` is ignored: we cannot decide yet.
    * Terminal status with no ``error_code`` \u2192 outcome from meta. For
      ``COMPLETED``/``APPROVED`` that is ``SUCCESS``.
    * Terminal status **with** an ``error_code`` \u2192 always ``FAILURE``,
      even if the status itself is ``COMPLETED``. The presence of an
      error code is the authoritative signal that something went wrong.
    """
    status_enum = TaskStatus(status) if not isinstance(status, TaskStatus) else status
    meta = TASK_STATUS_META[status_enum]
    if not meta.is_terminal:
        return meta.outcome
    if error_code:
        return StatusOutcome.FAILURE
    return meta.outcome


def derive_run_outcome(status: WorkflowRunStatus | str) -> StatusOutcome:
    """Outcome of a workflow run, derived from its status meta."""
    status_enum = WorkflowRunStatus(status) if not isinstance(status, WorkflowRunStatus) else status
    return WORKFLOW_RUN_STATUS_META[status_enum].outcome
