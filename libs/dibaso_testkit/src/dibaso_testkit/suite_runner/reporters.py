"""Reporters for suite runner results — DB persistence and structured output."""

from __future__ import annotations

import json
import uuid
from typing import Any

from dibaso_common.observability import log_call

from .runner import SuiteResult


@log_call("persist_suite_result")
async def persist_suite_result(
    conn: Any,
    *,
    plan_id: str,
    suite_result: SuiteResult,
) -> str:
    """Persist a SuiteResult to platform.extension_test_run.

    Returns the generated test_run_id.
    """
    test_run_id = str(uuid.uuid4())
    status = "PASSED" if suite_result.passed else "FAILED"

    await conn.execute(
        """
        INSERT INTO platform.extension_test_run(
            test_run_id, plan_id, suite_name, status, results_json
        )
        VALUES($1::uuid, $2::uuid, $3, $4, $5::jsonb)
        """,
        test_run_id,
        plan_id,
        suite_result.suite_id,
        status,
        json.dumps(suite_result.to_dict()),
    )

    return test_run_id


def format_suite_result_text(result: SuiteResult) -> str:
    """Format a suite result as human-readable text."""
    lines = [
        f"Suite: {result.suite_id} ({result.suite_type})",
        f"Status: {'PASSED' if result.passed else 'FAILED'}",
        f"Total: {result.total}  Passed: {result.passed_count}  "
        f"Failed: {result.failed_count}  Skipped: {result.skipped_count}",
        f"Duration: {result.duration_seconds:.2f}s",
        "",
    ]
    for r in result.results:
        marker = (
            "✅"
            if r.status == "PASSED"
            else "❌"
            if r.status in ("FAILED", "ERROR", "TIMEOUT")
            else "⏭"
        )
        lines.append(f"  {marker} {r.test_id}: {r.name} [{r.status}] ({r.duration_seconds:.2f}s)")
        if r.error:
            for err_line in r.error.strip().splitlines()[:5]:
                lines.append(f"      {err_line}")
    return "\n".join(lines)
