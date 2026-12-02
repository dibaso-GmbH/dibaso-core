"""Artifact checksums and ed25519 manifest signing (plan 160 E0).

Checksums are ``sha256:<hex>`` over file bytes. The optional manifest
signature is an ed25519 signature over the canonical JSON of
``(extension_id, version, artifact_checksums)``.

Verification is optional in dev. Production deployments set
``DIBASO_REQUIRE_PACKAGE_SIGNATURES=1``; when required, an unsigned or
invalid package is refused by the activator.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
from collections.abc import Mapping
from pathlib import Path


def file_checksum(path: Path) -> str:
    """Return ``sha256:<hex>`` over the bytes of *path*."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{digest}"


def text_checksum(text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def canonical_payload(
    extension_id: str, version: str, artifact_checksums: Mapping[str, str]
) -> bytes:
    """Canonical JSON (sorted keys, compact) of the signed manifest core."""
    payload = {
        "extension_id": extension_id,
        "version": version,
        "artifact_checksums": dict(sorted(artifact_checksums.items())),
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def signatures_required() -> bool:
    return os.environ.get("DIBASO_REQUIRE_PACKAGE_SIGNATURES", "").strip() in {"1", "true", "TRUE"}


def sign(
    private_key_b64: str, extension_id: str, version: str, artifact_checksums: Mapping[str, str]
) -> str:
    """Sign the canonical payload, returning a base64 signature."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    key = Ed25519PrivateKey.from_private_bytes(base64.b64decode(private_key_b64))
    sig = key.sign(canonical_payload(extension_id, version, artifact_checksums))
    return base64.b64encode(sig).decode("ascii")


def verify(
    public_key_b64: str,
    signature_b64: str,
    extension_id: str,
    version: str,
    artifact_checksums: Mapping[str, str],
) -> bool:
    """Verify a base64 ed25519 signature against the canonical payload."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_b64))
        key.verify(
            base64.b64decode(signature_b64),
            canonical_payload(extension_id, version, artifact_checksums),
        )
        return True
    except InvalidSignature, ValueError:
        return False


def generate_keypair() -> tuple[str, str]:
    """Generate a dev ed25519 keypair, returning (private_b64, public_b64)."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    priv = Ed25519PrivateKey.generate()
    priv_bytes = priv.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_bytes = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return base64.b64encode(priv_bytes).decode("ascii"), base64.b64encode(pub_bytes).decode("ascii")
