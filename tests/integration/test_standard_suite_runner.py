"""Integration tests for the standard suite runner."""

from __future__ import annotations

from pathlib import Path

import pytest
from dibaso_testkit.suite_runner import parse_manifest, run_suite


def test_run_simple_passing_suite() -> None:
    """A suite where all tests pass should report passed=True."""
    manifest = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": "simple-pass",
            "suite_type": "framework",
            "tests": [
                {
                    "test_id": "echo-ok",
                    "name": "Echo OK",
                    "command": "echo ok",
                    "timeout_seconds": 10,
                },
            ],
        }
    )
    result = run_suite(manifest)
    assert result.passed is True
    assert result.passed_count == 1
    assert result.failed_count == 0
    assert result.results[0].status == "PASSED"


def test_run_suite_with_failing_required_test() -> None:
    """A failing required test should make the suite fail."""
    manifest = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": "fail-required",
            "suite_type": "framework",
            "tests": [
                {
                    "test_id": "will-fail",
                    "name": "Will fail",
                    "command": "exit 1",
                    "timeout_seconds": 10,
                    "required": True,
                },
            ],
        }
    )
    result = run_suite(manifest)
    assert result.passed is False
    assert result.failed_count == 1
    assert result.results[0].status == "FAILED"


def test_run_suite_with_failing_optional_test() -> None:
    """A failing non-required test should not fail the suite."""
    manifest = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": "optional-fail",
            "suite_type": "framework",
            "tests": [
                {
                    "test_id": "ok",
                    "name": "OK",
                    "command": "echo ok",
                    "timeout_seconds": 10,
                    "required": True,
                },
                {
                    "test_id": "soft-fail",
                    "name": "Soft fail",
                    "command": "exit 1",
                    "timeout_seconds": 10,
                    "required": False,
                },
            ],
        }
    )
    result = run_suite(manifest)
    assert result.passed is True
    assert result.passed_count == 1
    assert result.failed_count == 1


def test_run_suite_timeout() -> None:
    """A test exceeding its timeout should report TIMEOUT."""
    manifest = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": "timeout-test",
            "suite_type": "framework",
            "tests": [
                {
                    "test_id": "slow",
                    "name": "Slow",
                    "command": "sleep 30",
                    "timeout_seconds": 1,
                    "required": True,
                },
            ],
        }
    )
    result = run_suite(manifest)
    assert result.passed is False
    assert result.results[0].status == "TIMEOUT"


def test_run_bundle_suite() -> None:
    """The customer_master_data_pack bundle suite manifest should be parseable and runnable.

    This test validates the manifest structure and runner integration.
    It runs only a lightweight synthetic test to avoid requiring the full DB stack.
    """
    repo_root = Path(__file__).resolve().parents[2]
    manifest_path = (
        repo_root / "examples" / "customer_master_data_pack" / "tests" / "suite_manifest.json"
    )
    if not manifest_path.exists():
        pytest.skip("Suite manifest not found")

    manifest = parse_manifest(manifest_path)
    assert manifest.suite_type == "bundle"
    assert manifest.bundle_id == "customer-master-data-pack"

    # Run a synthetic echo-based test to validate runner mechanics
    # (actual DB tests require the full pg_factory stack)
    synthetic = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": manifest.suite_id,
            "suite_type": "bundle",
            "bundle_id": manifest.bundle_id,
            "tests": [
                {
                    "test_id": "echo-validate",
                    "name": "Validate runner",
                    "command": "echo suite-runner-ok",
                    "timeout_seconds": 10,
                },
            ],
        }
    )
    result = run_suite(synthetic)
    assert result.passed is True
    assert result.suite_id == "customer-master-data-pack-bundle-suite"


def test_suite_result_to_dict() -> None:
    """SuiteResult.to_dict() produces a JSON-serializable dict."""
    manifest = parse_manifest(
        {
            "schema": "dibaso-suite-manifest/v1",
            "suite_id": "dict-test",
            "suite_type": "framework",
            "tests": [
                {"test_id": "ok", "name": "OK", "command": "echo ok", "timeout_seconds": 10},
            ],
        }
    )
    result = run_suite(manifest)
    d = result.to_dict()
    assert d["suite_id"] == "dict-test"
    assert d["passed"] is True
    assert isinstance(d["results"], list)
    assert d["results"][0]["test_id"] == "ok"
