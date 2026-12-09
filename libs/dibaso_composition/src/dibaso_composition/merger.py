"""Merges the ordered packages' artifacts into one effective snapshot."""

from typing import Any

from .models import EffectiveSnapshot, ExtensionPackage
from .snapshot import stable_hash

_KINDS = {"metadata_patches": "entity_patches", "ui_diffs": "ui_diffs", "mcp_diffs": "mcp_diffs"}


def merge_effective_snapshot(ordered_packages: list[ExtensionPackage]) -> EffectiveSnapshot:
    payload: dict[str, Any] = {field: [] for field in _KINDS.values()}
    security: dict[str, Any] = {"classifications": [], "portal_hidden_fields": []}
    for pkg in ordered_packages:
        for kind, field in _KINDS.items():
            payload[field] += [
                {
                    "extension_id": pkg.extension_id,
                    "artifact": rel,
                    "payload": pkg.artifact_json(rel),
                }
                for rel in pkg.artifacts.get(kind, [])
            ]
        sec = pkg.security or {}
        if sec.get("data_classification"):
            security["classifications"].append(
                {"extension_id": pkg.extension_id, "value": sec["data_classification"]}
            )
        if sec.get("portal_visibility") is False:
            security["portal_hidden_fields"].append(pkg.extension_id)
    payload["security"] = security
    return EffectiveSnapshot(**payload, hash=stable_hash(payload))
