"""Preview runner contracts (plan 165 G2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Scenario statuses. A SKIPPED scenario for a *selected* extension is a
# promotion failure in required-mode (see :mod:`required_mode`).
PASSED = "PASSED"
FAILED = "FAILED"
SKIPPED = "SKIPPED"


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    """Result of a single extension-owned e2e scenario in a preview run."""

    scenario_id: str
    extension_id: str
    status: str
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "extension_id": self.extension_id,
            "status": self.status,
            "detail": self.detail,
        }


@dataclass(slots=True)
class PreviewEvidence:
    """Structured evidence emitted by a hermetic preview run.

    Serialised to ``preview_evidence.json`` and embedded into the capsule so
    the production verifier can confirm a preview actually happened.
    """

    run_id: str
    schema_name: str
    tenant_id: str
    snapshot_id: str | None
    activated_extensions: list[str]
    scenario_results: list[dict[str, Any]]
    conformance: dict[str, Any]
    row_counts: dict[str, int]
    events: list[dict[str, Any]]
    passed: bool
    failures: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "schema_name": self.schema_name,
            "tenant_id": self.tenant_id,
            "snapshot_id": self.snapshot_id,
            "activated_extensions": list(self.activated_extensions),
            "scenario_results": list(self.scenario_results),
            "conformance": self.conformance,
            "row_counts": dict(self.row_counts),
            "events": list(self.events),
            "passed": self.passed,
            "failures": list(self.failures),
        }


@dataclass(slots=True)
class PreviewOutcome:
    """Terminal outcome of a preview run."""

    passed: bool
    evidence: PreviewEvidence
