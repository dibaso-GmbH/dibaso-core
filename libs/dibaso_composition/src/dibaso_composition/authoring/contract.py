"""Authoring contract types (plan 165 G0)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any


class DraftWorkspaceViolation(Exception):
    """Raised when an authoring agent attempts a write outside its draft."""


class ToolBoundaryViolation(Exception):
    """Raised when an authoring agent invokes a command outside the allowlist."""


@dataclass(frozen=True, slots=True)
class AuthoringIdentity:
    """Identity of the authoring agent.

    Authoring identities are deliberately distinct from human approvers,
    build/signing identities, and production activation identities. The
    ``principal_type`` is always ``AGENT`` for AI-authored capsules.
    """

    principal_id: str
    principal_type: str = "AGENT"
    model_alias: str | None = None
    provider_alias: str | None = None

    def __post_init__(self) -> None:
        if self.principal_type != "AGENT":
            raise ValueError("authoring identity must have principal_type=AGENT")


@dataclass(frozen=True, slots=True)
class AuthoringRequest:
    """A business requirement handed to the authoring agent."""

    requirement: str
    target_entities: tuple[str, ...] = ()
    requested_namespace_prefixes: tuple[str, ...] = ()
    constraints: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Evidence:
    """Provenance bundle for an authored capsule draft.

    Consumed by the admission controller (G1) and the artifact verifier (G3).
    """

    prompt_hash: str
    model_alias: str
    provider_alias: str
    tool_list: tuple[str, ...]
    changed_files: Mapping[str, str]  # relpath -> sha256:<hex>
    generated_tests: tuple[str, ...]
    validation_outputs: tuple[Mapping[str, Any], ...]
    known_limitations: tuple[str, ...]
    authoring_principal_id: str
    schema_version: str = "1"

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "prompt_hash": self.prompt_hash,
            "model_alias": self.model_alias,
            "provider_alias": self.provider_alias,
            "tool_list": list(self.tool_list),
            "changed_files": dict(sorted(self.changed_files.items())),
            "generated_tests": list(self.generated_tests),
            "validation_outputs": [dict(v) for v in self.validation_outputs],
            "known_limitations": list(self.known_limitations),
            "authoring_principal_id": self.authoring_principal_id,
        }


@dataclass(frozen=True, slots=True)
class CapsuleDraft:
    """An immutable description of an authored capsule draft on disk."""

    extension_id: str
    version: str
    workspace_root: str
    files: tuple[str, ...]  # workspace-relative paths
    evidence: Evidence

    def has_evidence(self) -> bool:
        return "evidence.json" in self.files
