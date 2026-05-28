#!/usr/bin/env python3
"""Micro-benchmark for R09 native workflow event projection.

Run::

    .venv/bin/python3 scripts/bench_workflow_projection.py

Prints median ms per call for the Python fallback vs the Rust binding at
1k / 10k / 100k events. Acceptance target (per
``_devel/archive/151_R09_workflow_event_projection_plan.yaml``): Rust >= 3x faster
on the 10k case.
"""

from __future__ import annotations

import json
import random
import statistics
import time
from typing import Any

from dibaso_workflows.replayer import _project_events_py


def make_stream(n: int, seed: int = 0) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    types = [
        "TASK_QUEUED",
        "TASK_RUNNING",
        "TASK_COMPLETED",
        "TASK_FAILED",
        "TASK_TIMED_OUT",
        "TASK_APPROVED",
        "TASK_WAITING_INPUT",
    ]
    nodes = [f"node_{i}" for i in range(50)]
    rows = []
    for seq in range(1, n + 1):
        rows.append(
            {
                "event_seq": seq,
                "event_type": rng.choice(types),
                "node_key": rng.choice(nodes),
                "attempt_no": rng.randint(0, 3),
                "error_code": rng.choice([None, None, "WF_TIMEOUT"]),
            }
        )
    return rows


def time_call(fn, *args, repeats: int = 5) -> float:
    samples = []
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn(*args)
        samples.append((time.perf_counter() - t0) * 1000.0)
    return statistics.median(samples)


def main() -> int:
    try:
        import dibaso_rust  # type: ignore[import-not-found]
    except ImportError:
        print("dibaso_rust binding not available — rebuild with `make rust-dev`")
        return 1

    print(f"{'n':>8} | {'python (ms)':>14} | {'rust (ms)':>12} | speedup")
    print("-" * 55)
    for n in (1_000, 10_000, 100_000):
        rows = make_stream(n)
        rows_json = json.dumps(rows)
        py_ms = time_call(_project_events_py, rows)
        rs_ms = time_call(dibaso_rust.project_workflow_events, rows_json)
        speedup = py_ms / rs_ms if rs_ms > 0 else float("inf")
        print(f"{n:>8} | {py_ms:>14.3f} | {rs_ms:>12.3f} | {speedup:>5.2f}x")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
