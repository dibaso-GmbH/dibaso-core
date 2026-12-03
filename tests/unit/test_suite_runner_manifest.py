"""Unit tests for the suite runner manifest parser."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from dibaso_testkit.suite_runner.manifest import (
    ManifestValidationError,
    parse_manifest,
)

VALID_MANIFEST = {
    "schema": "dibaso-suite-manifest/v1",
    "suite_id": "test-suite",
    "suite_type": "bundle",
    "bundle_id": "test-bundle",
    "description": "A test suite",
    "tests": [
        {
            "test_id": "t1",
            "name": "Test one",
            "command": "pytest tests/unit -k test_one -v",
            "timeout_seconds": 60,
            "required": True,
            "markers": ["unit"],
        },
        {
            "test_id": "t2",
            "name": "Test two",
            "command": "pytest tests/integration -k test_two -v",
            "required": False,
        },
    ],
    "metadata": {"phase": "2"},
}


def test_manifest_parse() -> None:
    manifest = parse_manifest(VALID_MANIFEST)
    assert manifest.suite_id == "test-suite"
    assert manifest.suite_type == "bundle"
    assert manifest.bundle_id == "test-bundle"
    assert len(manifest.tests) == 2
    assert manifest.tests[0].test_id == "t1"
    assert manifest.tests[0].timeout_seconds == 60
    assert manifest.tests[0].required is True
    assert manifest.tests[0].markers == ["unit"]
    assert manifest.tests[1].required is False
    assert manifest.tests[1].timeout_seconds == 300  # default
    assert manifest.metadata == {"phase": "2"}


def test_manifest_parse_from_json_string() -> None:
    manifest = parse_manifest(json.dumps(VALID_MANIFEST))
    assert manifest.suite_id == "test-suite"


def test_manifest_parse_from_file(tmp_path: Path) -> None:
    p = tmp_path / "suite.json"
    p.write_text(json.dumps(VALID_MANIFEST))
    manifest = parse_manifest(p)
    assert manifest.suite_id == "test-suite"


def test_manifest_rejects_wrong_schema() -> None:
    bad = {**VALID_MANIFEST, "schema": "wrong/v1"}
    with pytest.raises(ManifestValidationError, match="Unsupported schema"):
        parse_manifest(bad)


def test_manifest_rejects_missing_suite_id() -> None:
    bad = {k: v for k, v in VALID_MANIFEST.items() if k != "suite_id"}
    with pytest.raises(ManifestValidationError, match="suite_id"):
        parse_manifest(bad)


def test_manifest_rejects_invalid_suite_type() -> None:
    bad = {**VALID_MANIFEST, "suite_type": "custom"}
    with pytest.raises(ManifestValidationError, match="Invalid suite_type"):
        parse_manifest(bad)


def test_manifest_rejects_extension_without_extension_id() -> None:
    bad = {**VALID_MANIFEST, "suite_type": "extension", "extension_id": None}
    del bad["bundle_id"]
    with pytest.raises(ManifestValidationError, match="extension_id is required"):
        parse_manifest(bad)


def test_manifest_rejects_bundle_without_bundle_id() -> None:
    bad = {**VALID_MANIFEST, "bundle_id": None}
    with pytest.raises(ManifestValidationError, match="bundle_id is required"):
        parse_manifest(bad)


def test_manifest_rejects_empty_tests() -> None:
    bad = {**VALID_MANIFEST, "tests": []}
    with pytest.raises(ManifestValidationError, match="non-empty"):
        parse_manifest(bad)


def test_manifest_rejects_duplicate_test_ids() -> None:
    bad = {
        **VALID_MANIFEST,
        "tests": [
            {"test_id": "dup", "name": "A", "command": "echo a"},
            {"test_id": "dup", "name": "B", "command": "echo b"},
        ],
    }
    with pytest.raises(ManifestValidationError, match="Duplicate test_id"):
        parse_manifest(bad)


def test_manifest_rejects_test_missing_command() -> None:
    bad = {
        **VALID_MANIFEST,
        "tests": [{"test_id": "t1", "name": "T1"}],
    }
    with pytest.raises(ManifestValidationError, match="command"):
        parse_manifest(bad)


def test_customer_master_data_pack_manifest_parses() -> None:
    """The example bundle suite manifest should be valid."""
    repo_root = Path(__file__).resolve().parents[2]
    manifest_path = (
        repo_root / "examples" / "customer_master_data_pack" / "tests" / "suite_manifest.json"
    )
    if not manifest_path.exists():
        pytest.skip("Suite manifest not found")
    manifest = parse_manifest(manifest_path)
    assert manifest.suite_type == "bundle"
    assert manifest.bundle_id == "customer-master-data-pack"
    assert len(manifest.tests) >= 5
