"""Capsule artifact verifier (plan 165 G3)."""

import os
from pathlib import Path

from .capsule import (
    capsule_has_member,
    read_capsule_member,
    recompute_payload_digest_from_capsule,
)
from .contract import CapsuleArtifact, VerificationResult
from .cosign_signer import cosign_verify_blob

DEV_MODE_ENV = "DIBASO_EXTENSION_DEV_MODE"


def dev_mode_enabled() -> bool:
    return os.environ.get(DEV_MODE_ENV) == "1"


def verify_capsule(
    artifact: CapsuleArtifact,
    *,
    production: bool,
    cosign_pub_key: str | Path | None = None,
) -> VerificationResult:
    """Verify a capsule artifact prior to activation."""

    result = VerificationResult(ok=True)
    tar_path = artifact.tar_path

    if not Path(tar_path).is_file():
        result.add_failure(f"capsule tarball missing: {tar_path}")
        return result

    actual_payload_digest = recompute_payload_digest_from_capsule(tar_path)
    if actual_payload_digest != artifact.provenance.artifact_digest:
        result.add_failure(
            "provenance artifact_digest mismatch: "
            f"provenance={artifact.provenance.artifact_digest} "
            f"actual={actual_payload_digest}"
        )

    if not capsule_has_member(tar_path, "sbom.cdx.json"):
        result.add_failure("SBOM (sbom.cdx.json) missing from capsule")

    admission = read_capsule_member(tar_path, "admission.json") or {}
    verdict = str(admission.get("verdict", artifact.admission_verdict)).upper()
    if verdict not in {"ALLOW", "WARN"}:
        result.add_failure(f"admission verdict is {verdict}")

    if production:
        if not artifact.signed:
            result.add_failure("unsigned capsule rejected in production")
        elif artifact.signature_scheme != "cosign":
            result.add_failure(
                f"non-cosign signature rejected in production: {artifact.signature_scheme}"
            )
        elif cosign_pub_key is None:
            result.add_failure("cosign public key required to verify in production")
        elif not cosign_verify_blob(cosign_pub_key, artifact.signature_b64 or "", tar_path):
            result.add_failure("cosign signature verification failed")

        if not artifact.preview_evidence_present or not capsule_has_member(
            tar_path, "preview_evidence.json"
        ):
            result.add_failure("hermetic-preview evidence required in production")
    else:
        if not artifact.signed and not dev_mode_enabled():
            result.add_failure(
                "unsigned capsule requires DIBASO_EXTENSION_DEV_MODE=1 outside production"
            )

    return result
