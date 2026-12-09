"""Trusted extension capsule artifacts (plan 165 G3)."""

from .capsule import build_capsule
from .contract import CapsuleArtifact, Provenance, VerificationResult
from .cosign_signer import (
    cosign_available,
    cosign_generate_keypair,
    cosign_sign_blob,
    cosign_verify_blob,
)
from .provenance import build_provenance
from .sbom import generate_sbom, syft_available
from .verifier import verify_capsule

__all__ = [
    "CapsuleArtifact",
    "Provenance",
    "VerificationResult",
    "build_capsule",
    "build_provenance",
    "generate_sbom",
    "syft_available",
    "cosign_available",
    "cosign_generate_keypair",
    "cosign_sign_blob",
    "cosign_verify_blob",
    "verify_capsule",
]
