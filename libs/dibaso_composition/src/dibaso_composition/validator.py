from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from .models import Conflict, ExtensionBundle, ExtensionPackage
from .registry import package_registry_key

_SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schema" / "extension.manifest.schema.json"


@lru_cache(maxsize=1)
def _manifest_schema() -> dict[str, Any]:
    return json.loads(_SCHEMA_PATH.read_text("utf-8"))


def validate_manifest_dict(raw: dict[str, Any]) -> list[str]:
    """Validate a raw manifest dict against the JSON schema (plan 160 E0).

    Returns a list of human-readable validation error strings (empty when
    valid). Uses ``jsonschema`` if installed; otherwise performs a minimal
    required-key check so the function is always usable.
    """
    try:
        import jsonschema
    except ImportError:  # pragma: no cover - jsonschema is a dev/runtime dep
        required = _manifest_schema().get("required", [])
        return [f"missing required key: {k}" for k in required if k not in raw]
    validator = jsonschema.Draft202012Validator(_manifest_schema())
    return [
        f"{'/'.join(str(p) for p in e.path) or '<root>'}: {e.message}"
        for e in sorted(validator.iter_errors(raw), key=lambda e: list(e.path))
    ]


def validate_manifest_file(path: Path) -> list[str]:
    return validate_manifest_dict(json.loads(Path(path).read_text("utf-8")))


def validate_package(pkg: ExtensionPackage) -> list[Conflict]:
    issues: list[Conflict] = []
    if not pkg.extension_id:
        issues.append(Conflict("ERROR", "MISSING_EXTENSION_ID", "extension_id is required"))
    if not pkg.version:
        issues.append(Conflict("ERROR", "MISSING_VERSION", "version is required"))
    if not pkg.artifacts:
        issues.append(Conflict("WARNING", "NO_ARTIFACTS", "package contains no artifacts"))
    sec = pkg.security
    if sec.get("requires_hitl_for_activation") and sec.get("data_classification") is None:
        issues.append(
            Conflict(
                "WARNING",
                "SENSITIVE_EXTENSION_WITHOUT_CLASSIFICATION",
                "Sensitive extension should declare data_classification.",
                {"extension_id": pkg.extension_id},
            )
        )
    return issues


def validate_bundle(
    bundle: ExtensionBundle, packages: dict[str, ExtensionPackage]
) -> list[Conflict]:
    issues: list[Conflict] = []
    if not bundle.bundle_id:
        issues.append(Conflict("ERROR", "MISSING_BUNDLE_ID", "bundle_id is required"))
    seen: set[str] = set()
    for ref in bundle.extensions:
        eid = ref.get("extension_id") or ""
        version = ref.get("version") or ""
        if eid in seen:
            issues.append(
                Conflict("ERROR", "DUPLICATE_EXTENSION_REF", f"{eid} listed more than once")
            )
        seen.add(eid)
        if not version:
            issues.append(
                Conflict(
                    "ERROR",
                    "MISSING_EXTENSION_VERSION",
                    f"Bundle reference for {eid or '<unknown>'} must pin a version.",
                    {"extension_id": eid},
                )
            )
            continue
        if package_registry_key(eid, version) not in packages:
            issues.append(
                Conflict(
                    "ERROR",
                    "UNKNOWN_EXTENSION_VERSION",
                    f"Bundle references unknown extension {eid}@{version}",
                    {"extension_id": eid, "version": version},
                )
            )
    return issues
