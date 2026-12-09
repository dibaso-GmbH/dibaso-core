"""Parse and validate a ``dibaso-suite-manifest/v1`` suite manifest."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

SuiteType = Literal["framework", "extension", "bundle"]
_TYPE_ID = {"framework": None, "extension": "extension_id", "bundle": "bundle_id"}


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
    pass


def parse_manifest(source: str | Path | dict) -> SuiteManifest:
    """Parse a manifest from a file path, a JSON string or a dict; raise ManifestValidationError."""
    if isinstance(source, Path):
        source = source.read_text(encoding="utf-8")
    raw = json.loads(source) if isinstance(source, str) else source
    _validate(raw)
    fields = TestCase.__dataclass_fields__
    return SuiteManifest(
        suite_id=raw["suite_id"],
        suite_type=raw["suite_type"],
        tests=[TestCase(**{k: v for k, v in t.items() if k in fields}) for t in raw["tests"]],
        description=raw.get("description", ""),
        extension_id=raw.get("extension_id"),
        bundle_id=raw.get("bundle_id"),
        metadata=raw.get("metadata", {}),
    )


def _validate(raw: dict) -> None:
    if raw.get("schema") != "dibaso-suite-manifest/v1":
        raise ManifestValidationError(
            f"Unsupported schema: {raw.get('schema')!r}. Expected 'dibaso-suite-manifest/v1'."
        )
    for key in ("suite_id", "suite_type", "tests"):
        if key not in raw:
            raise ManifestValidationError(f"Missing required field: {key!r}")
    if raw["suite_type"] not in _TYPE_ID:
        raise ManifestValidationError(
            f"Invalid suite_type: {raw['suite_type']!r}. Must be one of {sorted(_TYPE_ID)}."
        )
    id_key = _TYPE_ID[raw["suite_type"]]
    if id_key and not raw.get(id_key):
        raise ManifestValidationError(
            f"{id_key} is required when suite_type is {raw['suite_type']!r}."
        )
    if not isinstance(raw["tests"], list) or not raw["tests"]:
        raise ManifestValidationError("tests must be a non-empty list.")
    seen: set[str] = set()
    for i, test in enumerate(raw["tests"]):
        if not isinstance(test, dict):
            raise ManifestValidationError(f"tests[{i}] must be an object.")
        for key in ("test_id", "name", "command"):
            if key not in test:
                raise ManifestValidationError(f"tests[{i}] missing required field: {key!r}")
        if test["test_id"] in seen:
            raise ManifestValidationError(f"Duplicate test_id: {test['test_id']!r}")
        seen.add(test["test_id"])
