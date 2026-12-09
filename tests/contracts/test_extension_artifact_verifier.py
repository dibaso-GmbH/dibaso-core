"""Contract tests for the capsule artifact verifier (plan 165 G3).

Covers the deterministic trust gate and the REAL cosign / syft integrations.
The cosign-dependent tests run when the ``cosign`` binary is installed
(mirrors ``DIBASO_AI_LIVE`` gating) and are skipped otherwise.
"""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path

import pytest
from dibaso_composition.artifact import (
    build_capsule,
    cosign_available,
    cosign_generate_keypair,
    cosign_sign_blob,
    syft_available,
    verify_capsule,
)
from dibaso_composition.artifact.capsule import (
    compute_payload_digest,
    recompute_payload_digest_from_capsule,
)


def _make_source(tmp_path: Path) -> Path:
    src = tmp_path / "ext"
    (src / "i18n").mkdir(parents=True)
    (src / "extension.manifest.json").write_text(
        json.dumps({"name": "acme.demo", "version": "1.0.0"}), encoding="utf-8"
    )
    (src / "i18n" / "en.json").write_text(json.dumps({"acme.demo.title": "Demo"}), encoding="utf-8")
    return src


def _build(tmp_path: Path, *, verdict: str = "ALLOW", preview: bool = True):
    src = _make_source(tmp_path)
    out = tmp_path / "capsule.tar"
    return build_capsule(
        src,
        out,
        extension_id="acme.demo",
        version="1.0.0",
        admission_verdict=verdict,
        source_ref="git@example:acme/demo#abc123",
        builder_id="dibaso/build@v1",
        build_params={"profile": "release"},
        dependencies=["dibaso_common>=1"],
        test_evidence={"unit": "passed"},
        preview_evidence={"runs": 1} if preview else None,
    )


def test_build_capsule_binds_payload_digest(tmp_path: Path):
    artifact = _build(tmp_path)
    assert artifact.digest.startswith("sha256:")
    assert artifact.provenance.artifact_digest == recompute_payload_digest_from_capsule(
        artifact.tar_path
    )
    assert artifact.sbom_present
    assert artifact.preview_evidence_present


def test_payload_digest_is_deterministic(tmp_path: Path):
    src = _make_source(tmp_path)
    assert compute_payload_digest(src) == compute_payload_digest(src)


def test_verifier_rejects_unsigned_in_production(tmp_path: Path):
    artifact = _build(tmp_path)
    result = verify_capsule(artifact, production=True)
    assert not result.ok
    assert any("unsigned capsule rejected in production" in f for f in result.failures)


def test_verifier_rejects_provenance_digest_mismatch(tmp_path: Path):
    artifact = _build(tmp_path)
    tampered_prov = dataclasses.replace(artifact.provenance, artifact_digest="sha256:deadbeef")
    tampered = dataclasses.replace(artifact, provenance=tampered_prov)
    result = verify_capsule(tampered, production=False)
    assert not result.ok
    assert any("artifact_digest mismatch" in f for f in result.failures)


def test_verifier_rejects_denied_admission(tmp_path: Path):
    artifact = _build(tmp_path, verdict="DENY")
    result = verify_capsule(artifact, production=False)
    assert not result.ok
    assert any("admission verdict is DENY" in f for f in result.failures)


def test_verifier_accepts_warn_admission(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("DIBASO_EXTENSION_DEV_MODE", "1")
    result = verify_capsule(_build(tmp_path, verdict="WARN"), production=False)
    assert result.ok, result.failures


def test_dev_mode_allows_unsigned_only_with_env(tmp_path: Path, monkeypatch):
    artifact = _build(tmp_path)

    monkeypatch.delenv("DIBASO_EXTENSION_DEV_MODE", raising=False)
    result = verify_capsule(artifact, production=False)
    assert not result.ok
    assert any("DIBASO_EXTENSION_DEV_MODE=1" in f for f in result.failures)

    monkeypatch.setenv("DIBASO_EXTENSION_DEV_MODE", "1")
    result = verify_capsule(artifact, production=False)
    assert result.ok, result.failures


def test_production_requires_preview_evidence(tmp_path: Path):
    artifact = _build(tmp_path, preview=False)
    # Pretend it is cosign-signed to isolate the preview-evidence requirement.
    signed = dataclasses.replace(artifact, signature_b64="x", signature_scheme="cosign")
    result = verify_capsule(signed, production=True, cosign_pub_key=None)
    assert not result.ok
    assert any("hermetic-preview evidence required" in f for f in result.failures)


@pytest.mark.skipif(not syft_available(), reason="syft binary not installed")
def test_sbom_generated_with_syft(tmp_path: Path):
    artifact = _build(tmp_path)
    from dibaso_composition.artifact.capsule import read_capsule_member

    sbom = read_capsule_member(artifact.tar_path, "sbom.cdx.json")
    assert sbom is not None
    assert sbom.get("bomFormat") == "CycloneDX"


@pytest.mark.skipif(not cosign_available(), reason="cosign binary not installed")
def test_cosign_sign_and_verify_roundtrip(tmp_path: Path):
    artifact = _build(tmp_path)
    key, pub = cosign_generate_keypair(tmp_path / "keys")
    sig = cosign_sign_blob(key, artifact.tar_path)
    signed = dataclasses.replace(
        artifact,
        signature_b64=sig,
        signature_scheme="cosign",
        signer_identity="local-keypair",
    )
    result = verify_capsule(signed, production=True, cosign_pub_key=pub)
    assert result.ok, result.failures


@pytest.mark.skipif(not cosign_available(), reason="cosign binary not installed")
def test_cosign_verify_rejects_tampered_tarball(tmp_path: Path):
    artifact = _build(tmp_path)
    key, pub = cosign_generate_keypair(tmp_path / "keys")
    sig = cosign_sign_blob(key, artifact.tar_path)
    # Tamper with the tarball bytes after signing.
    with open(artifact.tar_path, "ab") as fh:
        fh.write(b"\x00tamper")
    signed = dataclasses.replace(artifact, signature_b64=sig, signature_scheme="cosign")
    result = verify_capsule(signed, production=True, cosign_pub_key=pub)
    assert not result.ok
    assert any("cosign signature verification failed" in f for f in result.failures)
