from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import EffectiveSnapshot, ExtensionPackage
from .snapshot import stable_hash


def _load_json(root: str, relpath: str) -> dict[str, Any]:
    return json.loads((Path(root) / relpath).read_text())


def merge_effective_snapshot(ordered_packages: list[ExtensionPackage]) -> EffectiveSnapshot:
    entity_patches: list[dict[str, Any]] = []
    ui_diffs: list[dict[str, Any]] = []
    mcp_diffs: list[dict[str, Any]] = []
    security: dict[str, Any] = {"classifications": [], "portal_hidden_fields": []}

    for pkg in ordered_packages:
        for rel in pkg.artifacts.get("metadata_patches", []):
            entity_patches.append(
                {
                    "extension_id": pkg.extension_id,
                    "artifact": rel,
                    "payload": _load_json(pkg.root_dir, rel),
                }
            )
        for rel in pkg.artifacts.get("ui_diffs", []):
            ui_diffs.append(
                {
                    "extension_id": pkg.extension_id,
                    "artifact": rel,
                    "payload": _load_json(pkg.root_dir, rel),
                }
            )
        for rel in pkg.artifacts.get("mcp_diffs", []):
            mcp_diffs.append(
                {
                    "extension_id": pkg.extension_id,
                    "artifact": rel,
                    "payload": _load_json(pkg.root_dir, rel),
                }
            )
        sec = pkg.security or {}
        if sec.get("data_classification"):
            security["classifications"].append(
                {"extension_id": pkg.extension_id, "value": sec["data_classification"]}
            )
        if sec.get("portal_visibility") is False:
            security["portal_hidden_fields"].append(pkg.extension_id)

    payload = {
        "entity_patches": entity_patches,
        "ui_diffs": ui_diffs,
        "mcp_diffs": mcp_diffs,
        "security": security,
    }
    return EffectiveSnapshot(
        entity_patches=entity_patches,
        ui_diffs=ui_diffs,
        mcp_diffs=mcp_diffs,
        security=security,
        hash=stable_hash(payload),
    )
