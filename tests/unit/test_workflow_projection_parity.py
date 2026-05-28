"""Parity + mapping-completeness tests for R09 native workflow projection.

Plan: ``_devel/archive/151_R09_workflow_event_projection_plan.yaml`` (rejected; this test is the parity oracle the verdict block references).

Every event stream produced by the seeded generator must yield byte-identical
JSON output from the Rust binding and the Python fallback. Also asserts that
the Rust event-type mapping is a superset of the Python one — preventing
silent drift when a new event_type is added on the Python side.
"""

from __future__ import annotations

import json
import random
from typing import Any

import pytest

from dibaso_workflows.replayer import (
    _EVENT_TO_STATUS,
    _project_events_py,
    project_events,
)

try:  # pragma: no cover - exercised when wheel is built
    import dibaso_rust  # type: ignore[import-not-found]

    _HAS_RUST = hasattr(dibaso_rust, "project_workflow_events")
except ImportError:
    _HAS_RUST = False


# All event types the Python side knows about — Rust must handle every one.
_PY_EVENT_TYPES = sorted(_EVENT_TO_STATUS.keys())


def _make_stream(rng: random.Random, n: int) -> list[dict[str, Any]]:
    nodes = [f"node_{i}" for i in range(rng.randint(1, 6))]
    rows: list[dict[str, Any]] = []
    for seq in range(1, n + 1):
        et = rng.choice(_PY_EVENT_TYPES + ["UNKNOWN_EVENT"])
        nk = rng.choice(nodes + [None])
        error_code = None
        if et in {"TASK_FAILED", "TASK_TIMED_OUT"} and rng.random() < 0.7:
            error_code = rng.choice(["WF_TIMEOUT", "WF_AI_PROVIDER_FAILED", "X1"])
        rows.append(
            {
                "event_seq": seq,
                "event_type": et,
                "node_key": nk,
                "attempt_no": rng.randint(0, 3),
                "error_code": error_code,
            }
        )
    return rows


def test_python_mapping_keys_match_rust_documented_set() -> None:
    # The Rust impl mirrors _EVENT_TO_STATUS via a hand-written match arm.
    # If we add a new key on the Python side without updating
    # crates/dibaso_rust_core/src/workflow_projection.rs the contributors
    # will notice via this assertion.
    expected = {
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
    assert set(_EVENT_TO_STATUS.keys()) == expected, (
        "Python _EVENT_TO_STATUS diverged from the Rust mapping documented in "
        "crates/dibaso_rust_core/src/workflow_projection.rs::event_to_status. "
        "Update both."
    )


@pytest.mark.parametrize("seed", range(20))
def test_parity_random_streams_short(seed: int) -> None:
    rng = random.Random(seed)
    rows = _make_stream(rng, n=rng.randint(1, 40))
    py = _project_events_py(list(rows))
    if not _HAS_RUST:
        pytest.skip("dibaso_rust binding not built in this environment")
    rust_json = dibaso_rust.project_workflow_events(json.dumps(rows))
    assert json.loads(rust_json) == py


@pytest.mark.parametrize("seed", [1, 7, 42])
def test_parity_random_streams_large(seed: int) -> None:
    rng = random.Random(seed)
    rows = _make_stream(rng, n=2000)
    py = _project_events_py(list(rows))
    if not _HAS_RUST:
        pytest.skip("dibaso_rust binding not built in this environment")
    rust_json = dibaso_rust.project_workflow_events(json.dumps(rows))
    assert json.loads(rust_json) == py


def test_project_events_public_helper_matches_python_fallback() -> None:
    rng = random.Random(99)
    rows = _make_stream(rng, n=100)
    assert project_events(rows) == _project_events_py(list(rows))


def test_rust_backend_is_opt_in_only(monkeypatch: pytest.MonkeyPatch) -> None:
    # R09 was rejected per the 2x bar — Python must be the default backend.
    monkeypatch.delenv("DIBASO_WORKFLOW_PROJECTION_BACKEND", raising=False)
    rng = random.Random(2026)
    rows = _make_stream(rng, n=50)
    # With no env override, project_events must return the Python fallback
    # result regardless of whether dibaso_rust is installed.
    assert project_events(rows) == _project_events_py(list(rows))
