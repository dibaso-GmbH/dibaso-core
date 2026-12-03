"""Admission input/decision contract (plan 165 G1).

``ExtensionAdmissionInput`` is the JSON document handed to the Rego policy and
to the Python mirror. Keep this structure and the Rego ``input.*`` references
in lockstep — the parity test asserts both evaluators agree.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class SqlFacts:
    has_destructive: bool = False
    has_backfill: bool = False
    framework_object_mutations: list[str] = field(default_factory=list)
    out_of_schema_objects: list[str] = field(default_factory=list)


@dataclass(slots=True)
class I18nFacts:
    namespace_collisions: list[str] = field(default_factory=list)


@dataclass(slots=True)
class McpFacts:
    egress_hosts: list[str] = field(default_factory=list)
    egress_allowlist: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ArtifactFacts:
    has_inprocess_python: bool = False


@dataclass(slots=True)
class TestFacts:
    __test__ = False  # not a pytest test class
    count: int = 0
    e2e_count: int = 0


@dataclass(slots=True)
class ProvenanceFacts:
    signed: bool = False
    has_sbom: bool = False
    has_provenance: bool = False


@dataclass(slots=True)
class LifecycleFacts:
    has_uninstall_path: bool = False


@dataclass(slots=True)
class Approvals:
    destructive_migration: bool = False


@dataclass(slots=True)
class AdmissionContext:
    production: bool = False


@dataclass(slots=True)
class ExtensionAdmissionInput:
    extension_id: str
    version: str
    sql: SqlFacts = field(default_factory=SqlFacts)
    i18n: I18nFacts = field(default_factory=I18nFacts)
    mcp: McpFacts = field(default_factory=McpFacts)
    artifacts: ArtifactFacts = field(default_factory=ArtifactFacts)
    tests: TestFacts = field(default_factory=TestFacts)
    provenance: ProvenanceFacts = field(default_factory=ProvenanceFacts)
    lifecycle: LifecycleFacts = field(default_factory=LifecycleFacts)
    approvals: Approvals = field(default_factory=Approvals)
    context: AdmissionContext = field(default_factory=AdmissionContext)

    def to_input_document(self) -> dict[str, Any]:
        """The exact JSON shape consumed by Rego ``input.*`` and the mirror."""
        return asdict(self)


@dataclass(frozen=True, slots=True)
class AdmissionReason:
    code: str
    message: str


@dataclass(frozen=True, slots=True)
class AdmissionDecision:
    verdict: str  # ALLOW | DENY | WARN
    denies: tuple[AdmissionReason, ...] = ()
    warns: tuple[AdmissionReason, ...] = ()

    @property
    def allowed(self) -> bool:
        return self.verdict == "ALLOW"

    @classmethod
    def from_opa(cls, payload: dict[str, Any]) -> AdmissionDecision:
        return cls(
            verdict=payload.get("verdict", "DENY"),
            denies=tuple(
                AdmissionReason(code=r["code"], message=r["message"])
                for r in payload.get("denies", [])
            ),
            warns=tuple(
                AdmissionReason(code=r["code"], message=r["message"])
                for r in payload.get("warns", [])
            ),
        )

    def reason_codes(self) -> set[str]:
        return {r.code for r in self.denies} | {r.code for r in self.warns}
