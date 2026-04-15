from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Literal


ConflictSeverity = Literal["ERROR", "WARNING"]
MigrationClass = Literal[
    "ADDITIVE_SAFE",
    "ADDITIVE_REQUIRES_BACKFILL",
    "DESTRUCTIVE",
    "MANUAL",
]


@dataclass(slots=True)
class ExtensionPackage:
    extension_id: str
    version: str
    kind: str
    description: str
    framework_version_range: str = ">=0.10,<0.99"
    target_entities: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    before: list[str] = field(default_factory=list)
    after: list[str] = field(default_factory=list)
    conflicts_with: list[str] = field(default_factory=list)
    priority: int = 100
    capabilities: list[str] = field(default_factory=list)
    security: dict[str, Any] = field(default_factory=dict)
    artifacts: dict[str, Any] = field(default_factory=dict)
    match_config: dict[str, Any] = field(default_factory=dict)
    root_dir: str = ""


@dataclass(slots=True)
class ExtensionBundle:
    bundle_id: str
    version: str
    description: str
    extensions: list[dict[str, str]]
    ordering_overrides: list[dict[str, Any]] = field(default_factory=list)
    activation_policy: dict[str, Any] = field(default_factory=dict)
    root_dir: str = ""


@dataclass(slots=True)
class Conflict:
    severity: ConflictSeverity
    code: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class EffectiveSnapshot:
    entity_patches: list[dict[str, Any]]
    ui_diffs: list[dict[str, Any]]
    mcp_diffs: list[dict[str, Any]]
    security: dict[str, Any]
    hash: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ActivationPlan:
    plan_id: str
    bundle_id: str
    bundle_version: str
    selected_extensions: list[str]
    selected_extension_refs: list[dict[str, str]]
    resolved_order: list[str]
    hard_conflicts: list[Conflict]
    soft_collisions: list[Conflict]
    migration_plan: dict[str, Any]
    test_plan: dict[str, Any]
    snapshot: EffectiveSnapshot
    requires_hitl: bool
    auto_promote_eligible: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "bundle_id": self.bundle_id,
            "bundle_version": self.bundle_version,
            "selected_extensions": self.selected_extensions,
            "selected_extension_refs": self.selected_extension_refs,
            "resolved_order": self.resolved_order,
            "hard_conflicts": [c.to_dict() for c in self.hard_conflicts],
            "soft_collisions": [c.to_dict() for c in self.soft_collisions],
            "migration_plan": self.migration_plan,
            "test_plan": self.test_plan,
            "snapshot": self.snapshot.to_dict(),
            "requires_hitl": self.requires_hitl,
            "auto_promote_eligible": self.auto_promote_eligible,
        }
