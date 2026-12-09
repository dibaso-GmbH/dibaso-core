"""Run each test case of a SuiteManifest as a subprocess; the suite passes when every required case passes."""

import shlex
import subprocess
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

from .manifest import SuiteManifest, TestCase

TestStatus = Literal["PASSED", "FAILED", "SKIPPED", "ERROR", "TIMEOUT"]


@dataclass(slots=True)
class TestResult:
    test_id: str
    name: str
    status: TestStatus
    duration_seconds: float = 0.0
    output: str = ""
    error: str = ""


@dataclass(slots=True)
class SuiteResult:
    suite_id: str
    suite_type: str
    passed: bool
    results: list[TestResult] = field(default_factory=list)
    total: int = 0
    passed_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    duration_seconds: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """JSON-ready dict; per-test output and error are cut to 4096 characters."""
        data = asdict(self)
        for r in data["results"]:
            r["output"], r["error"] = r["output"][:4096], r["error"][:4096]
        return data


def _run_test_case(tc: TestCase) -> TestResult:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            shlex.split(tc.command), capture_output=True, text=True, timeout=tc.timeout_seconds
        )
    except subprocess.TimeoutExpired:
        return TestResult(
            tc.test_id,
            tc.name,
            "TIMEOUT",
            tc.timeout_seconds,
            error=f"Test timed out after {tc.timeout_seconds}s.",
        )
    except Exception as exc:
        return TestResult(tc.test_id, tc.name, "ERROR", time.monotonic() - start, error=str(exc))
    duration = time.monotonic() - start
    if proc.returncode == 0:
        return TestResult(tc.test_id, tc.name, "PASSED", duration, proc.stdout)
    if proc.returncode == 5:
        return TestResult(
            tc.test_id,
            tc.name,
            "SKIPPED",
            duration,
            proc.stdout,
            "No tests collected (exit code 5).",
        )
    return TestResult(tc.test_id, tc.name, "FAILED", duration, proc.stdout, proc.stderr)


def run_suite(manifest: SuiteManifest) -> SuiteResult:
    start = time.monotonic()
    results = [_run_test_case(tc) for tc in manifest.tests]
    statuses = [r.status for r in results]
    return SuiteResult(
        suite_id=manifest.suite_id,
        suite_type=manifest.suite_type,
        passed=all(
            r.status == "PASSED"
            for r, tc in zip(results, manifest.tests, strict=True)
            if tc.required
        ),
        results=results,
        total=len(results),
        passed_count=statuses.count("PASSED"),
        failed_count=sum(s in ("FAILED", "ERROR", "TIMEOUT") for s in statuses),
        skipped_count=statuses.count("SKIPPED"),
        duration_seconds=time.monotonic() - start,
        metadata=manifest.metadata,
    )
