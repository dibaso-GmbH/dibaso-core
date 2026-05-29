"""Trusted extension capsule artifacts (plan 165 G3).

A *capsule artifact* is an immutable, digest-addressed tarball that bundles
everything the platform needs to make a trust decision before activation:

  * the extension manifest + declarative artifact files,
  * a CycloneDX **SBOM** (``sbom.cdx.json``),
  * a SLSA-style **provenance** attestation (``provenance.json``),
  * the **admission** verdict (``admission.json``),
  * (optionally) the hermetic-preview **evidence** (``preview_evidence.json``),
  * a detached **signature** over the tarball digest.

Signing/verification uses **REAL cosign** (Sigstore) when the ``cosign`` binary
is available. The internal ed25519 signer (``dibaso_composition.signing``) is
an offline-dev-only fallback that is **never** accepted in production. Live
cosign conformance is gated behind binary availability (mirrors
``DIBASO_AI_LIVE``); the SBOM generator likewise prefers ``syft`` and falls
back to a deterministic minimal CycloneDX document.
"""

from __future__ import annotations

from .capsule import build_capsule, compute_digest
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
    "compute_digest",
    "build_provenance",
    "generate_sbom",
    "syft_available",
    "cosign_available",
    "cosign_generate_keypair",
    "cosign_sign_blob",
    "cosign_verify_blob",
    "verify_capsule",
]
