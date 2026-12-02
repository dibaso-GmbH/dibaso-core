"""Native replay & versioning — Temporal-philosophy ideas
``replayer_regression_harness``, ``patched_marker_versioning``, and
``append_only_event_history`` ported into pure dibaso code.

See ``_devel/130_native_vs_temporal.yaml`` -> ``N9_native_replayer_and_versioning``.

DETERMINISTIC ZONE
------------------
This module is part of the deterministic interpreter zone — it MUST NOT
read wall clock or random sources. Replay verification consumes events
already persisted in ``biz_run_event``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from dibaso_common.errors import AppError

from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.runtime import (
    compute_ready_tasks,
    transition_run_status,
)

# ---------------------------------------------------------------------------
# Interpreter versioning
# ---------------------------------------------------------------------------

CURRENT_INTERPRETER_VERSION: str = "1"
"""Bumped whenever the native interpreter's decision semantics change in a
backwards-incompatible way. A bump REQUIRES adding an entry to
:data:`INTERPRETER_PATCHES` so old runs continue to see the pre-patch
behavior via :func:`patched`."""


# change_id -> set of interpreter_versions where the patch is ACTIVE.
# A run started under a version not in this set must see the pre-patch path.
INTERPRETER_PATCHES: dict[str, frozenset[str]] = {
    # Example seed; no patches yet for v1.
}


def patched(run_interpreter_version: str, change_id: str) -> bool:
    """Deterministic version-gate helper.

    Mirrors Temporal's ``workflow.patched()`` semantics. Returns True when
    the named patch is active for the run's pinned interpreter_version.
    The result is a pure function of the two string arguments — no DB,
    no wall clock, no random — so it is safe inside the deterministic
    zone and inside the replayer.
    """
    return run_interpreter_version in INTERPRETER_PATCHES.get(change_id, frozenset())


# ---------------------------------------------------------------------------
# Replay
# ---------------------------------------------------------------------------

# Event types that carry task-status transitions and are therefore replay-relevant.
_TASK_STATUS_EVENT_TYPES: frozenset[str] = frozenset(
    {
        "TASK_QUEUED",
        "TASK_RUNNING",
        "TASK_COMPLETED",
        "TASK_FAILED",
        "TASK_TIMED_OUT",
        "TASK_CANCELED",
        "TASK_APPROVED",
        "TASK_WAITING_INPUT",
        "TASK_WAITING_APPROVAL",
        "TASK_RETRY_WAIT",
    }
)


# Map event_type -> resulting TaskStatus when the event applies. Only the
# subset that has an unambiguous status mapping is included.
_EVENT_TO_STATUS: dict[str, TaskStatus] = {
    "TASK_QUEUED": TaskStatus.QUEUED,
    "TASK_RUNNING": TaskStatus.RUNNING,
    "TASK_COMPLETED": TaskStatus.COMPLETED,
    "TASK_FAILED": TaskStatus.FAILED,
    "TASK_TIMED_OUT": TaskStatus.TIMED_OUT,
    "TASK_CANCELED": TaskStatus.CANCELED,
    "TASK_APPROVED": TaskStatus.APPROVED,
    "TASK_WAITING_INPUT": TaskStatus.WAITING_INPUT,
    "TASK_WAITING_APPROVAL": TaskStatus.WAITING_APPROVAL,
    "TASK_RETRY_WAIT": TaskStatus.RETRY_WAIT,
}


@dataclass(frozen=True, slots=True)
class CapturedEvent:
    """Replay-relevant subset of ``workflow.biz_run_event``.

    The replayer needs (node_key, event_type, attempt_no) and, for
    ``GATEWAY_DECISION`` events, the recorded ``data`` (chosen branch). Other
    columns are intentionally ignored so captured fixtures remain stable.
    """

    node_key: str | None
    event_type: str
    attempt_no: int = 0
    data: Mapping[str, Any] | None = None


@dataclass(frozen=True, slots=True)
class ReplayDivergence:
    """A single point where current interpreter disagreed with history."""

    at_step: int
    node_key: str | None
    expected: tuple[str, ...]
    actual: tuple[str, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class ReplayReport:
    """Outcome of :meth:`NativeReplayer.replay`."""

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
    """Re-runs the deterministic interpreter against a captured event stream.

    Asserts that the same scheduler decisions (``compute_next_tasks`` /
    ``transition_run_status``) emerge today as the ones recorded in the
    captured history. Any divergence is reported with full context.
    """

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

            # Gateway decisions are recorded as append-only events; replay them
            # so branch-aware readiness matches the original run deterministically.
            if evt.event_type == "GATEWAY_DECISION":
                chosen = (evt.data or {}).get("chosen")
                if evt.node_key is not None and chosen is not None:
                    gateway_decisions[evt.node_key] = str(chosen)
                continue

            # Skip events that are not task status transitions.
            if evt.event_type not in _EVENT_TO_STATUS:
                continue
            if evt.node_key is None:
                continue

            # Before applying the event, ask the current interpreter what it
            # would do, and check the upcoming event is consistent with one
            # of those choices. For TASK_QUEUED events we expect the node to be
            # in the current gateway-aware ready set (using replayed gateway
            # decisions). For other status changes we just apply them.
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

        ok = not divergences
        return ReplayReport(
            ok=ok,
            final_run_status=run_status,
            final_task_statuses=dict(task_statuses),
            divergences=tuple(divergences),
        )


def _coerce(raw: Mapping[str, Any] | CapturedEvent) -> CapturedEvent:
    if isinstance(raw, CapturedEvent):
        return raw
    data = raw.get("data") or raw.get("data_json")
    if isinstance(data, str):
        import json as _json

        try:
            data = _json.loads(data)
        except ValueError, TypeError:
            data = None
    return CapturedEvent(
        node_key=raw.get("node_key"),
        event_type=str(raw["event_type"]),
        attempt_no=int(raw.get("attempt_no", 0) or 0),
        data=data if isinstance(data, Mapping) else None,
    )


# ──────────────────────────────────────────────────────────────────────────
# R09 — native Rust event projection (REJECTED — see _devel/archive/151_R09_*.yaml).
# ──────────────────────────────────────────────────────────────────────────


def project_events(events: Iterable[Mapping[str, Any] | CapturedEvent]) -> dict:
    """Fold an ordered event stream into a final state projection.

    The fast path delegates to the Rust binding `dibaso_rust.project_workflow_events`.
    The Python fallback yields a byte-identical result. Output schema:

        {
          "final_run_status": str,
          "final_task_statuses": dict[node_key, status],
          "last_error_codes": dict[node_key, error_code],
          "last_event_seq": int,
          "event_count": int,
        }
    """
    import json as _json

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

    # R09 verdict (2026-05-28): the JSON-over-FFI boundary makes the Rust path
    # ~17x SLOWER than the Python dict fold at 100k events (bench:
    # `scripts/bench_workflow_projection.py`). The candidate is REJECTED per
    # the 2x bar in `_devel/archive/150_rust_optimisation_plan.yaml`. The Rust binding
    # is retained for parity testing only and is gated behind an opt-in env.
    import os as _os

    backend = _os.environ.get("DIBASO_WORKFLOW_PROJECTION_BACKEND", "python").lower()
    if backend != "rust":
        return _project_events_py(rows)
    try:
        import dibaso_rust  # type: ignore[import-not-found]

        out_json = dibaso_rust.project_workflow_events(_json.dumps(rows))
        return _json.loads(out_json)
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
    """Python fallback for project_events — byte-identical to Rust impl."""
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


__all__ = [
    "CURRENT_INTERPRETER_VERSION",
    "CapturedEvent",
    "INTERPRETER_PATCHES",
    "NativeReplayer",
    "ReplayDivergence",
    "ReplayReport",
    "patched",
    "project_events",
]
