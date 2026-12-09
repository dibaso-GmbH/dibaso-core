"""Suite runner — executes test cases from a parsed SuiteManifest."""

from __future__ import annotations

import asyncio
import shlex
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Literal

from dibaso_common.observability import log_call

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
        return {
            "suite_id": self.suite_id,
            "suite_type": self.suite_type,
            "passed": self.passed,
            "total": self.total,
            "passed_count": self.passed_count,
            "failed_count": self.failed_count,
            "skipped_count": self.skipped_count,
            "duration_seconds": self.duration_seconds,
            "results": [
                {
                    "test_id": r.test_id,
                    "name": r.name,
                    "status": r.status,
                    "duration_seconds": r.duration_seconds,
                    "output": r.output[:4096],
                    "error": r.error[:4096],
                }
                for r in self.results
            ],
            "metadata": self.metadata,
        }


def _run_test_case(tc: TestCase) -> TestResult:
    """Run a single test case as a subprocess."""
    start = time.monotonic()
    try:
        proc = subprocess.run(
            shlex.split(tc.command),
            capture_output=True,
            text=True,
            timeout=tc.timeout_seconds,
        )
        duration = time.monotonic() - start
        if proc.returncode == 0:
            return TestResult(
                test_id=tc.test_id,
                name=tc.name,
                status="PASSED",
                duration_seconds=duration,
                output=proc.stdout,
            )
        elif proc.returncode == 5:
            # pytest exit code 5 = no tests collected
            return TestResult(
                test_id=tc.test_id,
                name=tc.name,
                status="SKIPPED",
                duration_seconds=duration,
                output=proc.stdout,
                error="No tests collected (exit code 5).",
            )
        else:
            return TestResult(
                test_id=tc.test_id,
                name=tc.name,
                status="FAILED",
                duration_seconds=duration,
                output=proc.stdout,
                error=proc.stderr,
            )
    except subprocess.TimeoutExpired:
        return TestResult(
            test_id=tc.test_id,
            name=tc.name,
            status="TIMEOUT",
            duration_seconds=tc.timeout_seconds,
            error=f"Test timed out after {tc.timeout_seconds}s.",
        )
    except Exception as exc:
        return TestResult(
            test_id=tc.test_id,
            name=tc.name,
            status="ERROR",
            duration_seconds=time.monotonic() - start,
            error=str(exc),
        )


def run_suite(manifest: SuiteManifest) -> SuiteResult:
    """Execute all test cases in a suite manifest sequentially.

    Returns a SuiteResult with aggregated pass/fail status.
    The suite is considered failed if any *required* test fails.
    """
    suite_start = time.monotonic()
    results: list[TestResult] = []

    for tc in manifest.tests:
        result = _run_test_case(tc)
        results.append(result)

    suite_duration = time.monotonic() - suite_start
    passed_count = sum(1 for r in results if r.status == "PASSED")
    failed_count = sum(1 for r in results if r.status in ("FAILED", "ERROR", "TIMEOUT"))
    skipped_count = sum(1 for r in results if r.status == "SKIPPED")

    # Suite passes if all *required* tests pass
    required_failures = [
        r
        for r, tc in zip(results, manifest.tests, strict=True)
        if tc.required and r.status != "PASSED"
    ]
    suite_passed = len(required_failures) == 0

    return SuiteResult(
        suite_id=manifest.suite_id,
        suite_type=manifest.suite_type,
        passed=suite_passed,
        results=results,
        total=len(results),
        passed_count=passed_count,
        failed_count=failed_count,
        skipped_count=skipped_count,
        duration_seconds=suite_duration,
        metadata=manifest.metadata,
    )


@log_call("run_suite_async")
async def run_suite_async(manifest: SuiteManifest) -> SuiteResult:
    """Run suite in a thread pool to avoid blocking the event loop."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, run_suite, manifest)
