"""Suite manifest parsing and validation."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal


SuiteType = Literal["framework", "extension", "bundle"]


@dataclass(slots=True)
class TestCase:
    test_id: str
    name: str
    command: str
    timeout_seconds: int = 300
    required: bool = True
    markers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class SuiteManifest:
    suite_id: str
    suite_type: SuiteType
    tests: list[TestCase]
    description: str = ""
    extension_id: str | None = None
    bundle_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class ManifestValidationError(Exception):
    """Raised when a suite manifest fails validation."""


def parse_manifest(source: str | Path | dict) -> SuiteManifest:
    """Parse a suite manifest from a file path, JSON string, or dict.

    Raises ManifestValidationError on invalid input.
    """
    if isinstance(source, Path):
        raw = json.loads(source.read_text(encoding="utf-8"))
    elif isinstance(source, str):
        raw = json.loads(source)
    else:
        raw = source

    _validate_raw(raw)

    tests = [
        TestCase(
            test_id=t["test_id"],
            name=t["name"],
            command=t["command"],
            timeout_seconds=t.get("timeout_seconds", 300),
            required=t.get("required", True),
            markers=t.get("markers", []),
        )
        for t in raw["tests"]
    ]

    return SuiteManifest(
        suite_id=raw["suite_id"],
        suite_type=raw["suite_type"],
        tests=tests,
        description=raw.get("description", ""),
        extension_id=raw.get("extension_id"),
        bundle_id=raw.get("bundle_id"),
        metadata=raw.get("metadata", {}),
    )


def _validate_raw(raw: dict) -> None:
    """Validate required fields and constraints."""
    if raw.get("schema") != "dibaso-suite-manifest/v1":
        raise ManifestValidationError(
            f"Unsupported schema: {raw.get('schema')!r}. Expected 'dibaso-suite-manifest/v1'."
        )

    for required_field in ("suite_id", "suite_type", "tests"):
        if required_field not in raw:
            raise ManifestValidationError(f"Missing required field: {required_field!r}")

    if raw["suite_type"] not in ("framework", "extension", "bundle"):
        raise ManifestValidationError(
            f"Invalid suite_type: {raw['suite_type']!r}. "
            f"Must be 'framework', 'extension', or 'bundle'."
        )

    if raw["suite_type"] == "extension" and not raw.get("extension_id"):
        raise ManifestValidationError("extension_id is required when suite_type is 'extension'.")

    if raw["suite_type"] == "bundle" and not raw.get("bundle_id"):
        raise ManifestValidationError("bundle_id is required when suite_type is 'bundle'.")

    if not isinstance(raw["tests"], list) or len(raw["tests"]) == 0:
        raise ManifestValidationError("tests must be a non-empty list.")

    seen_ids: set[str] = set()
    for i, test in enumerate(raw["tests"]):
        if not isinstance(test, dict):
            raise ManifestValidationError(f"tests[{i}] must be an object.")
        for req in ("test_id", "name", "command"):
            if req not in test:
                raise ManifestValidationError(f"tests[{i}] missing required field: {req!r}")
        if test["test_id"] in seen_ids:
            raise ManifestValidationError(f"Duplicate test_id: {test['test_id']!r}")
        seen_ids.add(test["test_id"])
