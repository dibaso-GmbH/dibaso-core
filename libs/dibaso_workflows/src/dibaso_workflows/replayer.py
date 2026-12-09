"""Native replay and interpreter versioning: replay checks, ``patched()`` gates and the event projection.

DETERMINISTIC ZONE
------------------
This module is part of the deterministic interpreter zone — it MUST NOT
read wall clock or random sources. Replay verification consumes events
already persisted in ``biz_run_event``.
"""

import json
import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from dibaso_common.errors import AppError

from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.runtime import compute_ready_tasks, transition_run_status

CURRENT_INTERPRETER_VERSION: str = "1"

INTERPRETER_PATCHES: dict[str, frozenset[str]] = {}


def patched(run_interpreter_version: str, change_id: str) -> bool:
    """Whether patch ``change_id`` is active for a run pinned to ``run_interpreter_version``."""
    return run_interpreter_version in INTERPRETER_PATCHES.get(change_id, frozenset())


_EVENT_TO_STATUS: dict[str, TaskStatus] = {
    f"TASK_{s}": s
    for s in (
        TaskStatus.QUEUED,
        TaskStatus.RUNNING,
        TaskStatus.COMPLETED,
        TaskStatus.FAILED,
        TaskStatus.TIMED_OUT,
        TaskStatus.CANCELED,
        TaskStatus.APPROVED,
        TaskStatus.WAITING_INPUT,
        TaskStatus.WAITING_APPROVAL,
        TaskStatus.RETRY_WAIT,
    )
}


@dataclass(frozen=True, slots=True)
class CapturedEvent:
    """Replay-relevant subset of a ``biz_run_event`` row; ``data`` carries a GATEWAY_DECISION's choice."""

    node_key: str | None
    event_type: str
    attempt_no: int = 0
    data: Mapping[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class ReplayDivergence:
    at_step: int
    node_key: str | None
    expected: tuple[str, ...]
    actual: tuple[str, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class ReplayReport:
    ok: bool
    final_run_status: WorkflowRunStatus
    final_task_statuses: Mapping[str, TaskStatus]
    divergences: tuple[ReplayDivergence, ...] = field(default_factory=tuple)

    def raise_if_diverged(self) -> None:
        if self.ok:
            return
        first = self.divergences[0] if self.divergences else None
        raise AppError(
            "WF_REPLAY_DIVERGED",
            meta={
                "node": first.node_key if first else "<unknown>",
                "expected": ",".join(first.expected) if first else "",
                "actual": ",".join(first.actual) if first else "",
            },
        )


class NativeReplayer:
    """Re-runs the interpreter over a captured event stream and reports where today's decisions differ."""

    def replay(
        self,
        compiled: CompiledWorkflow,
        events: Iterable[Mapping[str, Any] | CapturedEvent],
    ) -> ReplayReport:
        task_statuses: dict[str, TaskStatus] = {}
        run_status = WorkflowRunStatus.QUEUED
        divergences: list[ReplayDivergence] = []
        gateway_decisions: dict[str, str] = {}

        for step, raw in enumerate(events):
            evt = _coerce(raw)
            if evt.event_type == "GATEWAY_DECISION":
                chosen = (evt.data or {}).get("chosen")
                if evt.node_key is not None and chosen is not None:
                    gateway_decisions[evt.node_key] = str(chosen)
                continue
            if evt.event_type not in _EVENT_TO_STATUS or evt.node_key is None:
                continue
            if evt.event_type == "TASK_QUEUED":
                expected_ready = set(
                    compute_ready_tasks(task_statuses, compiled, gateway_decisions)
                )
                if evt.node_key not in expected_ready:
                    divergences.append(
                        ReplayDivergence(
                            at_step=step,
                            node_key=evt.node_key,
                            expected=tuple(sorted(expected_ready)),
                            actual=(evt.node_key,),
                            reason="TASK_QUEUED for node not in current ready set",
                        )
                    )
            task_statuses[evt.node_key] = _EVENT_TO_STATUS[evt.event_type]
            run_status = transition_run_status(run_status, task_statuses)

        return ReplayReport(
            ok=not divergences,
            final_run_status=run_status,
            final_task_statuses=dict(task_statuses),
            divergences=tuple(divergences),
        )


def _coerce(raw: Mapping[str, Any] | CapturedEvent) -> CapturedEvent:
    if isinstance(raw, CapturedEvent):
        return raw
    data = raw.get("data") or raw.get("data_json")
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except ValueError, TypeError:
            data = None
    return CapturedEvent(
        node_key=raw.get("node_key"),
        event_type=str(raw["event_type"]),
        attempt_no=int(raw.get("attempt_no", 0) or 0),
        data=data if isinstance(data, Mapping) else None,
    )


def project_events(events: Iterable[Mapping[str, Any] | CapturedEvent]) -> dict:
    """Fold an ordered event stream into final run/task statuses, last error codes and counters.

    Python by default; ``DIBASO_WORKFLOW_PROJECTION_BACKEND=rust`` opts into the byte-identical Rust
    fold, kept for parity tests only because it was ~17x slower (R09, rejected).
    """
    rows: list[dict[str, Any]] = []
    for idx, raw in enumerate(events):
        if isinstance(raw, CapturedEvent):
            rows.append(
                {
                    "event_seq": idx + 1,
                    "event_type": raw.event_type,
                    "node_key": raw.node_key,
                    "attempt_no": raw.attempt_no,
                    "error_code": None,
                }
            )
        else:
            rows.append(
                {
                    "event_seq": int(raw.get("event_seq", idx + 1)),
                    "event_type": str(raw["event_type"]),
                    "node_key": raw.get("node_key"),
                    "attempt_no": int(raw.get("attempt_no", 0) or 0),
                    "error_code": raw.get("error_code"),
                }
            )

    backend = os.environ.get("DIBASO_WORKFLOW_PROJECTION_BACKEND", "python").lower()
    if backend != "rust":
        return _project_events_py(rows)
    try:
        import dibaso_rust

        out_json = dibaso_rust.project_workflow_events(json.dumps(rows))
        return json.loads(out_json)
    except ImportError, ValueError:
        return _project_events_py(rows)


_EVENT_TO_STATUS_STR = {k: v.value for k, v in _EVENT_TO_STATUS.items()}
_TERMINAL_OK = {"COMPLETED", "APPROVED"}
_TERMINAL_FAIL = {"FAILED", "TIMED_OUT", "CANCELED"}
_WAITING = {"WAITING_INPUT", "WAITING_APPROVAL", "RETRY_WAIT"}


def _derive_run_status_str(task_statuses: dict[str, str]) -> str:
    if not task_statuses:
        return "QUEUED"
    if all(s in _TERMINAL_OK for s in task_statuses.values()):
        return "COMPLETED"
    if any(s in _TERMINAL_FAIL for s in task_statuses.values()):
        return "FAILED"
    if any(s in _WAITING for s in task_statuses.values()):
        return "WAITING"
    if any(s == "RUNNING" for s in task_statuses.values()):
        return "RUNNING"
    return "QUEUED"


def _project_events_py(rows: list[dict[str, Any]]) -> dict:
    task_statuses: dict[str, str] = {}
    last_error: dict[str, str] = {}
    last_seq = 0
    for r in rows:
        last_seq = int(r["event_seq"])
        nk = r.get("node_key")
        if nk is None:
            continue
        status = _EVENT_TO_STATUS_STR.get(r["event_type"])
        if status is None:
            continue
        task_statuses[nk] = status
        ec = r.get("error_code")
        if ec:
            last_error[nk] = ec
        else:
            last_error.pop(nk, None)
    return {
        "final_run_status": _derive_run_status_str(task_statuses),
        "final_task_statuses": dict(sorted(task_statuses.items())),
        "last_error_codes": dict(sorted(last_error.items())),
        "last_event_seq": last_seq,
        "event_count": len(rows),
    }
