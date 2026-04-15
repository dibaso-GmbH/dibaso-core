from __future__ import annotations

from .models import Conflict, ExtensionBundle, ExtensionPackage
from .registry import package_registry_key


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


def validate_bundle(bundle: ExtensionBundle, packages: dict[str, ExtensionPackage]) -> list[Conflict]:
    issues: list[Conflict] = []
    if not bundle.bundle_id:
        issues.append(Conflict("ERROR", "MISSING_BUNDLE_ID", "bundle_id is required"))
    seen: set[str] = set()
    for ref in bundle.extensions:
        eid = ref.get("extension_id") or ""
        version = ref.get("version") or ""
        if eid in seen:
            issues.append(Conflict("ERROR", "DUPLICATE_EXTENSION_REF", f"{eid} listed more than once"))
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
