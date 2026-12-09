"""SLSA-style provenance builder for capsule artifacts (plan 165 G3)."""

from typing import Any

from .contract import Provenance


def build_provenance(
    *,
    source_ref: str,
    builder_id: str,
    build_params: dict[str, Any],
    artifact_digest: str,
    dependencies: list[str] | None = None,
    test_evidence: dict[str, Any] | None = None,
    admission_verdict: str,
    slsa_level: int = 2,
) -> Provenance:

    return Provenance(
        source_ref=source_ref,
        builder_id=builder_id,
        build_params=dict(build_params),
        artifact_digest=artifact_digest,
        dependencies=list(dependencies or []),
        test_evidence=dict(test_evidence or {}),
        admission_verdict=admission_verdict,
        slsa_level=slsa_level,
    )
