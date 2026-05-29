"""Capsule artifact verifier (plan 165 G3).

The verifier is the deterministic gate between a built capsule and activation.
Production activation accepts **only** signed, digest-addressed capsules whose:

  * signature verifies (REAL cosign; the internal ed25519 dev signer is never
    accepted in production),
  * payload digest matches ``provenance.artifact_digest``,
  * SBOM is present,
  * admission verdict is ``ALLOW``,
  * hermetic-preview evidence is present.

Unsigned filesystem examples are accepted **only** in development, and only
when ``DIBASO_EXTENSION_DEV_MODE=1`` is explicitly set.
"""

from __future__ import annotations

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
    """Verify a capsule artifact prior to activation.

    In *production* mode every trust requirement is mandatory. Outside
    production, an unsigned capsule is tolerated only when dev mode is enabled.
    """

    result = VerificationResult(ok=True)
    tar_path = artifact.tar_path

    if not Path(tar_path).is_file():
        result.add_failure(f"capsule tarball missing: {tar_path}")
        return result

    # 1. Payload digest must match the provenance binding.
    actual_payload_digest = recompute_payload_digest_from_capsule(tar_path)
    if actual_payload_digest != artifact.provenance.artifact_digest:
        result.add_failure(
            "provenance artifact_digest mismatch: "
            f"provenance={artifact.provenance.artifact_digest} "
            f"actual={actual_payload_digest}"
        )

    # 2. SBOM presence.
    if not capsule_has_member(tar_path, "sbom.cdx.json"):
        result.add_failure("SBOM (sbom.cdx.json) missing from capsule")

    # 3. Admission verdict must be ALLOW.
    admission = read_capsule_member(tar_path, "admission.json") or {}
    verdict = str(admission.get("verdict", artifact.admission_verdict)).upper()
    if verdict != "ALLOW":
        result.add_failure(f"admission verdict is not ALLOW: {verdict}")

    # 4. Signature handling.
    if production:
        if not artifact.signed:
            result.add_failure("unsigned capsule rejected in production")
        elif artifact.signature_scheme != "cosign":
            result.add_failure(
                "non-cosign signature rejected in production: "
                f"{artifact.signature_scheme}"
            )
        elif cosign_pub_key is None:
            result.add_failure("cosign public key required to verify in production")
        elif not cosign_verify_blob(cosign_pub_key, artifact.signature_b64 or "", tar_path):
            result.add_failure("cosign signature verification failed")

        # 5. Preview evidence required in production.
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
