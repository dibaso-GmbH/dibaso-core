from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

ConflictSeverity = Literal["ERROR", "WARNING"]
MigrationClass = Literal[
    "ADDITIVE_SAFE",
    "ADDITIVE_REQUIRES_BACKFILL",
    "DESTRUCTIVE",
    "MANUAL",
]

DependencyKind = Literal[
    "depends",
    "pre_depends",
    "recommends",
    "suggests",
    "enhances",
    "conflicts",
    "replaces",
    "breaks",
]


@dataclass(frozen=True)
class DependencyEdge:
    """A package-manager-style dependency edge (plan 160 E0)."""

    target: str  # extension_id OR capability id
    version: str | None = None  # version range spec ("^1.0", ">=1,<2", ...)
    kind: DependencyKind = "depends"
    reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"target": self.target, "kind": self.kind}
        if self.version:
            out["version"] = self.version
        if self.reason:
            out["reason"] = self.reason
        return out


@dataclass(frozen=True)
class CapabilityDecl:
    """A capability/virtual-package this extension provides (plan 160 E0)."""

    id: str
    version: str

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "version": self.version}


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
    mcp_endpoints: list[dict[str, Any]] = field(default_factory=list)
    root_dir: str = ""
    # --- plan 160 E0 package-capsule fields ---
    depends: tuple[DependencyEdge, ...] = ()
    pre_depends: tuple[DependencyEdge, ...] = ()
    recommends: tuple[DependencyEdge, ...] = ()
    suggests: tuple[DependencyEdge, ...] = ()
    enhances: tuple[DependencyEdge, ...] = ()
    breaks: tuple[DependencyEdge, ...] = ()
    replaces: tuple[DependencyEdge, ...] = ()
    conflicts: tuple[DependencyEdge, ...] = ()
    provides: tuple[CapabilityDecl, ...] = ()
    signature: str | None = None
    artifact_checksums: Mapping[str, str] = field(default_factory=dict)

    def all_dependency_edges(self) -> tuple[DependencyEdge, ...]:
        """Every declared edge, including conflicts_with normalised in."""
        return (
            *self.depends,
            *self.pre_depends,
            *self.recommends,
            *self.suggests,
            *self.enhances,
            *self.breaks,
            *self.replaces,
        )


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
    admission: dict[str, Any] | None = None
    admission_facts: dict[str, Any] | None = None
    migration_sql: dict[str, str] = field(default_factory=dict)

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
            "admission": self.admission,
            "admission_facts": self.admission_facts,
        }
