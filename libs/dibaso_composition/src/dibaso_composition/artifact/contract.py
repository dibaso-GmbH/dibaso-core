"""Capsule artifact + provenance + verification result types (plan 165 G3)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class Provenance:
    """SLSA-style build provenance for a capsule artifact.

    Captures *how* the artifact was produced so a verifier can decide whether
    to trust it. ``artifact_digest`` MUST equal the digest of the signed
    tarball; the verifier rejects any mismatch.
    """

    source_ref: str
    builder_id: str
    build_params: dict[str, Any]
    artifact_digest: str
    dependencies: list[str]
    test_evidence: dict[str, Any]
    admission_verdict: str
    slsa_level: int = 2
    schema_version: str = "1"

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "slsa_level": self.slsa_level,
            "source_ref": self.source_ref,
            "builder_id": self.builder_id,
            "build_params": dict(sorted(self.build_params.items())),
            "artifact_digest": self.artifact_digest,
            "dependencies": list(self.dependencies),
            "test_evidence": self.test_evidence,
            "admission_verdict": self.admission_verdict,
        }


@dataclass(frozen=True, slots=True)
class CapsuleArtifact:
    """An immutable, digest-addressed capsule artifact on disk."""

    extension_id: str
    version: str
    tar_path: str
    digest: str  # sha256:<hex> over the tarball bytes
    provenance: Provenance
    admission_verdict: str
    sbom_present: bool
    preview_evidence_present: bool
    signature_b64: str | None = None
    signature_scheme: str | None = None  # "cosign" | "ed25519-dev" | None
    signer_identity: str | None = None

    @property
    def signed(self) -> bool:
        return bool(self.signature_b64)


@dataclass(slots=True)
class VerificationResult:
    """Outcome of verifying a capsule artifact before activation."""

    ok: bool
    failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add_failure(self, msg: str) -> None:
        self.ok = False
        self.failures.append(msg)

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)
