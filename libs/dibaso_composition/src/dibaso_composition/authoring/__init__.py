"""Agent authoring contract (plan 165 G0).

This package defines the narrow, auditable boundary inside which an AI agent
may author an extension capsule. The deterministic core of the platform
(package model, admission, signing, preview, activation) trusts NOTHING the
agent produces until it has passed the downstream gates — but G0 makes the
authoring step itself safe and observable:

  * **Draft-workspace confinement** — an agent may only write inside a
    per-draft workspace directory. Any attempt to write outside (the real
    examples tree, libs, production config) is refused.
  * **Narrow tool boundary** — the agent may run only an allowlisted set of
    validation/test commands. It cannot call production activation, run
    arbitrary production SQL, touch signing keys, or perform network egress.
  * **Evidence** — every draft carries an ``evidence.json`` recording the
    prompt hash, model/provider alias, tool list, changed files (with
    checksums), generated tests, validation command outputs, and known
    limitations. This is the provenance the admission controller (G1) and
    verifier (G3) consume.

Identities are kept distinct: the authoring agent identity is never the human
approver, the build/signing identity, or the production activation identity.
"""

from __future__ import annotations

from .contract import (
    AuthoringIdentity,
    AuthoringRequest,
    CapsuleDraft,
    DraftWorkspaceViolation,
    Evidence,
    ToolBoundaryViolation,
)
from .evidence import build_evidence
from .workspace import APPROVED_VALIDATION_COMMANDS, DraftWorkspace

__all__ = [
    "AuthoringIdentity",
    "AuthoringRequest",
    "CapsuleDraft",
    "DraftWorkspace",
    "DraftWorkspaceViolation",
    "Evidence",
    "ToolBoundaryViolation",
    "APPROVED_VALIDATION_COMMANDS",
    "build_evidence",
]
