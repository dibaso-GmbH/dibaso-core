from __future__ import annotations

from collections import defaultdict
from dataclasses import asdict, dataclass, field
from heapq import heappop, heappush
from typing import Any, Literal

PatchKind = Literal["field", "ui", "tool", "security", "tests"]
ConflictSeverity = Literal["ERROR", "WARNING"]


@dataclass(slots=True)
class ExtensionPatch:
    patch_id: str
    extension_id: str
    kind: PatchKind
    target: dict[str, Any]
    payload: dict[str, Any]
    order_hint: int = 100


@dataclass(slots=True)
class ExtensionManifest:
    extension_id: str
    version: str
    description: str
    dependencies: list[str] = field(default_factory=list)
    before: list[str] = field(default_factory=list)
    after: list[str] = field(default_factory=list)
    priority: int = 100
    patches: list[ExtensionPatch] = field(default_factory=list)


@dataclass(slots=True)
class ExtensionConflict:
    severity: ConflictSeverity
    code: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ExtensionExecutionPlan:
    extension_order: list[str]
    ui_anchor_orders: list[dict[str, Any]]
    conflicts: list[ExtensionConflict]

    def to_dict(self) -> dict[str, Any]:
        return {
            "extension_order": self.extension_order,
            "ui_anchor_orders": self.ui_anchor_orders,
            "conflicts": [asdict(c) for c in self.conflicts],
        }


def _field_signature(patch: ExtensionPatch) -> tuple[Any, ...]:
    return (
        patch.target.get("entity_key"),
        patch.target.get("field_key"),
        patch.payload.get("data_type"),
        patch.payload.get("storage_target"),
        patch.payload.get("nullable"),
    )


def _tool_signature(patch: ExtensionPatch) -> tuple[Any, ...]:
    return (
        patch.target.get("tool_name"),
        patch.target.get("field_key"),
        patch.payload.get("type"),
        patch.payload.get("required"),
    )


def detect_extension_conflicts(manifests: list[ExtensionManifest]) -> list[ExtensionConflict]:
    conflicts: list[ExtensionConflict] = []

    # Field collisions: same entity+field but incompatible storage/typing => hard conflict.
    seen_fields: dict[tuple[str, str], tuple[tuple[Any, ...], str]] = {}
    for manifest in manifests:
        for patch in manifest.patches:
            if patch.kind != "field":
                continue
            key = (patch.target.get("entity_key", ""), patch.target.get("field_key", ""))
            sig = _field_signature(patch)
            if key in seen_fields and seen_fields[key][0] != sig:
                conflicts.append(
                    ExtensionConflict(
                        severity="ERROR",
                        code="FIELD_DEFINITION_CONFLICT",
                        message=f"Field {key[0]}.{key[1]} is defined incompatibly by multiple extensions.",
                        details={
                            "first_extension": seen_fields[key][1],
                            "second_extension": manifest.extension_id,
                            "first_signature": seen_fields[key][0],
                            "second_signature": sig,
                        },
                    )
                )
            else:
                seen_fields[key] = (sig, manifest.extension_id)

    # UI anchor collisions: same control key on same page section => hard conflict.
    seen_controls: dict[tuple[str, str, str], str] = {}
    shared_anchors: defaultdict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for manifest in manifests:
        for patch in manifest.patches:
            if patch.kind != "ui":
                continue
            control_key = patch.payload.get("control_key")
            k = (
                patch.target.get("form_key", ""),
                patch.target.get("section_key", ""),
                control_key,
            )
            if k in seen_controls and seen_controls[k] != manifest.extension_id:
                conflicts.append(
                    ExtensionConflict(
                        severity="ERROR",
                        code="UI_CONTROL_KEY_CONFLICT",
                        message=f"UI control key {control_key} is introduced twice on the same form section.",
                        details={
                            "form_key": k[0],
                            "section_key": k[1],
                            "control_key": control_key,
                            "first_extension": seen_controls[k],
                            "second_extension": manifest.extension_id,
                        },
                    )
                )
            else:
                seen_controls[k] = manifest.extension_id

            shared_anchors[
                (
                    patch.target.get("form_key", ""),
                    patch.target.get("section_key", ""),
                    patch.payload.get("anchor_control", ""),
                    patch.payload.get("insert_mode", "after"),
                )
            ].append(
                {
                    "extension_id": manifest.extension_id,
                    "control_key": control_key,
                    "order_hint": patch.order_hint,
                    "priority": manifest.priority,
                }
            )

    for anchor, items in shared_anchors.items():
        if len(items) > 1:
            conflicts.append(
                ExtensionConflict(
                    severity="WARNING",
                    code="UI_ANCHOR_ORDER_REQUIRED",
                    message="Multiple extensions target the same UI anchor; deterministic ordering will be applied.",
                    details={
                        "form_key": anchor[0],
                        "section_key": anchor[1],
                        "anchor_control": anchor[2],
                        "insert_mode": anchor[3],
                        "extensions": [i["extension_id"] for i in items],
                    },
                )
            )

    # Tool conflicts: same tool field patched incompatibly.
    seen_tool_fields: dict[tuple[str, str], tuple[tuple[Any, ...], str]] = {}
    for manifest in manifests:
        for patch in manifest.patches:
            if patch.kind != "tool":
                continue
            key = (patch.target.get("tool_name", ""), patch.target.get("field_key", ""))
            sig = _tool_signature(patch)
            if key in seen_tool_fields and seen_tool_fields[key][0] != sig:
                conflicts.append(
                    ExtensionConflict(
                        severity="ERROR",
                        code="TOOL_SCHEMA_CONFLICT",
                        message=f"Tool field {key[0]}.{key[1]} has incompatible schema patches.",
                        details={
                            "first_extension": seen_tool_fields[key][1],
                            "second_extension": manifest.extension_id,
                            "first_signature": seen_tool_fields[key][0],
                            "second_signature": sig,
                        },
                    )
                )
            else:
                seen_tool_fields[key] = (sig, manifest.extension_id)

    return conflicts


def _toposort(
    manifests: list[ExtensionManifest], user_overrides: list[tuple[str, str]] | None = None
) -> tuple[list[str], list[ExtensionConflict]]:
    manifest_by_id = {m.extension_id: m for m in manifests}
    indegree: dict[str, int] = {m.extension_id: 0 for m in manifests}
    edges: defaultdict[str, set[str]] = defaultdict(set)
    conflicts: list[ExtensionConflict] = []

    def add_edge(src: str, dst: str, code: str) -> None:
        if src not in manifest_by_id or dst not in manifest_by_id:
            conflicts.append(
                ExtensionConflict(
                    severity="WARNING",
                    code=code,
                    message="Extension order rule references an unknown extension and was ignored.",
                    details={"source": src, "target": dst},
                )
            )
            return
        if dst not in edges[src]:
            edges[src].add(dst)
            indegree[dst] += 1

    for m in manifests:
        for dep in m.dependencies:
            add_edge(dep, m.extension_id, "UNKNOWN_DEPENDENCY_REFERENCE")
        for after in m.after:
            add_edge(after, m.extension_id, "UNKNOWN_AFTER_REFERENCE")
        for before in m.before:
            add_edge(m.extension_id, before, "UNKNOWN_BEFORE_REFERENCE")

    for src, dst in user_overrides or []:
        add_edge(src, dst, "UNKNOWN_OVERRIDE_REFERENCE")

    heap: list[tuple[int, str]] = []
    for m in manifests:
        if indegree[m.extension_id] == 0:
            heappush(heap, (m.priority, m.extension_id))

    order: list[str] = []
    while heap:
        _, current = heappop(heap)
        order.append(current)
        for nxt in sorted(edges[current]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heappush(heap, (manifest_by_id[nxt].priority, nxt))

    if len(order) != len(manifests):
        unresolved = sorted(k for k, v in indegree.items() if v > 0)
        conflicts.append(
            ExtensionConflict(
                severity="ERROR",
                code="ORDERING_CYCLE",
                message="The extension dependency graph contains a cycle and needs an override or redesign.",
                details={"unresolved_extensions": unresolved},
            )
        )
    return order, conflicts


def build_execution_plan(
    manifests: list[ExtensionManifest],
    user_overrides: list[tuple[str, str]] | None = None,
) -> ExtensionExecutionPlan:
    conflicts = detect_extension_conflicts(manifests)
    order, order_conflicts = _toposort(manifests, user_overrides=user_overrides)
    conflicts.extend(order_conflicts)

    topo_index = {ext_id: i for i, ext_id in enumerate(order)}
    ui_anchors: defaultdict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for manifest in manifests:
        for patch in manifest.patches:
            if patch.kind != "ui":
                continue
            anchor = (
                patch.target.get("form_key", ""),
                patch.target.get("section_key", ""),
                patch.payload.get("anchor_control", ""),
                patch.payload.get("insert_mode", "after"),
            )
            ui_anchors[anchor].append(
                {
                    "extension_id": manifest.extension_id,
                    "control_key": patch.payload.get("control_key"),
                    "label": patch.payload.get("label"),
                    "order_hint": patch.order_hint,
                    "topo_rank": topo_index.get(manifest.extension_id, 1_000_000),
                    "priority": manifest.priority,
                }
            )

    ui_anchor_orders: list[dict[str, Any]] = []
    for anchor, items in sorted(ui_anchors.items()):
        ordered = sorted(
            items,
            key=lambda x: (
                x["topo_rank"],
                x["priority"],
                x["order_hint"],
                x["extension_id"],
                x["control_key"],
            ),
        )
        ui_anchor_orders.append(
            {
                "form_key": anchor[0],
                "section_key": anchor[1],
                "anchor_control": anchor[2],
                "insert_mode": anchor[3],
                "order": [{k: v for k, v in item.items() if k != "topo_rank"} for item in ordered],
            }
        )

    return ExtensionExecutionPlan(
        extension_order=order, ui_anchor_orders=ui_anchor_orders, conflicts=conflicts
    )
