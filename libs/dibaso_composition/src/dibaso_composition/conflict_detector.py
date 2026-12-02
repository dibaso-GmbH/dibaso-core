from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Conflict, ExtensionPackage


def _load_json(root: str, relpath: str) -> dict[str, Any]:
    return json.loads((Path(root) / relpath).read_text())


def _is_field_definition_patch(data: dict[str, Any]) -> bool:
    return "field_key" in data and any(
        key in data for key in ("data_type", "physical_table", "physical_column")
    )


def detect_conflicts(packages: list[ExtensionPackage]) -> tuple[list[Conflict], list[Conflict]]:
    hard: list[Conflict] = []
    soft: list[Conflict] = []

    field_defs: dict[tuple[str, str], tuple[str, str, bool, str]] = {}
    tool_fields: dict[tuple[str, str], tuple[str, bool, str]] = {}
    ui_targets: dict[tuple[str, str, str], list[str]] = {}

    pkg_map = {p.extension_id: p for p in packages}

    # Declared conflicts
    selected = set(pkg_map)
    for pkg in packages:
        for c in pkg.conflicts_with:
            if c in selected:
                hard.append(
                    Conflict(
                        "ERROR",
                        "DECLARED_EXTENSION_CONFLICT",
                        f"{pkg.extension_id} conflicts with {c}",
                        {"left": pkg.extension_id, "right": c},
                    )
                )

    for pkg in packages:
        # metadata patches
        for rel in pkg.artifacts.get("metadata_patches", []):
            data = _load_json(pkg.root_dir, rel)
            if _is_field_definition_patch(data):
                key = (data.get("entity_key", ""), data["field_key"])
                sig = (
                    str(data.get("data_type")),
                    str(data.get("physical_table")),
                    bool(data.get("nullable", True)),
                    pkg.extension_id,
                )
                if key in field_defs:
                    prev = field_defs[key]
                    if prev[:3] != sig[:3]:
                        hard.append(
                            Conflict(
                                "ERROR",
                                "FIELD_DEFINITION_CONFLICT",
                                f"Incompatible field definition for {key[0]}.{key[1]}",
                                {
                                    "extensions": [prev[3], pkg.extension_id],
                                    "left": {
                                        "data_type": prev[0],
                                        "physical_table": prev[1],
                                        "nullable": prev[2],
                                    },
                                    "right": {
                                        "data_type": sig[0],
                                        "physical_table": sig[1],
                                        "nullable": sig[2],
                                    },
                                },
                            )
                        )
                else:
                    field_defs[key] = sig
        # ui diffs
        for rel in pkg.artifacts.get("ui_diffs", []):
            data = _load_json(pkg.root_dir, rel)
            form = data.get("form", "unknown")
            patch = data.get("patch", {})
            section = patch.get("section", "unknown")
            anchor = patch.get("insert_after") or patch.get("insert_before") or "__append__"
            ui_targets.setdefault((form, section, anchor), []).append(pkg.extension_id)

        # mcp diffs
        for rel in pkg.artifacts.get("mcp_diffs", []):
            data = _load_json(pkg.root_dir, rel)
            tool = data.get("tool", "unknown")
            change = data.get("change", {})
            field = change.get("field") or {}
            key = (tool, field.get("name", "unknown"))
            sig = (str(field.get("type")), bool(field.get("required", False)), pkg.extension_id)
            if key in tool_fields:
                prev = tool_fields[key]
                if prev[:2] != sig[:2]:
                    hard.append(
                        Conflict(
                            "ERROR",
                            "MCP_TOOL_FIELD_CONFLICT",
                            f"Incompatible MCP tool field for {tool}.{field.get('name')}",
                            {
                                "extensions": [prev[2], pkg.extension_id],
                                "left": {"type": prev[0], "required": prev[1]},
                                "right": {"type": sig[0], "required": sig[1]},
                            },
                        )
                    )
            else:
                tool_fields[key] = sig

    for (form, section, anchor), ext_ids in ui_targets.items():
        if len(ext_ids) > 1:
            soft.append(
                Conflict(
                    "WARNING",
                    "UI_SECTION_PATCH_COLLISION",
                    f"Multiple extensions patch {form}/{section} at anchor {anchor}",
                    {"form": form, "section": section, "anchor": anchor, "extensions": ext_ids},
                )
            )

    return hard, soft
