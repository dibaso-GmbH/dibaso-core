"""Capsule artifact builder + digest helpers (plan 165 G3).

Layout inside a capsule tarball::

    payload/<extension files...>     # manifest + declarative artifacts
    sbom.cdx.json                    # CycloneDX SBOM
    provenance.json                  # SLSA-style provenance attestation
    admission.json                   # admission verdict document
    preview_evidence.json            # hermetic-preview evidence (optional)

The *payload digest* is computed deterministically over the payload members
(``sha256`` of each ``relpath`` + content) and is what the provenance binds via
``artifact_digest``. The *capsule digest* is the ``sha256`` of the whole
tarball — the immutable, content-addressed identity used for production
activation and signing.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tarfile
import tempfile
from pathlib import Path
from typing import Any

from .contract import CapsuleArtifact, Provenance
from .provenance import build_provenance
from .sbom import generate_sbom

_PAYLOAD_PREFIX = "payload"
_SCAN_EXCLUDES = {".venv", "venv", "node_modules", "__pycache__", ".git", "dist", "build"}


def _iter_payload_files(source_dir: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(source_dir.rglob("*")):
        if not path.is_file():
            continue
        if any(part in _SCAN_EXCLUDES for part in path.relative_to(source_dir).parts):
            continue
        files.append(path)
    return files


def compute_payload_digest(source_dir: str | Path) -> str:
    """Deterministic ``sha256:<hex>`` digest over the payload members."""

    src = Path(source_dir)
    hasher = hashlib.sha256()
    for path in _iter_payload_files(src):
        rel = path.relative_to(src).as_posix()
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(hashlib.sha256(path.read_bytes()).hexdigest().encode("ascii"))
        hasher.update(b"\n")
    return f"sha256:{hasher.hexdigest()}"


def compute_digest(path: str | Path) -> str:
    """Compute ``sha256:<hex>`` over the bytes of *path*."""

    hasher = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            hasher.update(chunk)
    return f"sha256:{hasher.hexdigest()}"


def _add_dir(tar: tarfile.TarFile, root: Path, arc_prefix: str) -> None:
    for path in _iter_payload_files(root):
        rel = path.relative_to(root).as_posix()
        info = tarfile.TarInfo(name=f"{arc_prefix}/{rel}")
        data = path.read_bytes()
        info.size = len(data)
        info.mtime = 0  # deterministic
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        import io

        tar.addfile(info, io.BytesIO(data))


def _add_json(tar: tarfile.TarFile, name: str, payload: dict[str, Any]) -> None:
    import io

    data = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
    info = tarfile.TarInfo(name=name)
    info.size = len(data)
    info.mtime = 0
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    tar.addfile(info, io.BytesIO(data))


def build_capsule(
    source_dir: str | Path,
    out_path: str | Path,
    *,
    extension_id: str,
    version: str,
    admission_verdict: str,
    source_ref: str,
    builder_id: str,
    build_params: dict[str, Any] | None = None,
    dependencies: list[str] | None = None,
    test_evidence: dict[str, Any] | None = None,
    sbom: dict[str, Any] | None = None,
    admission_document: dict[str, Any] | None = None,
    preview_evidence: dict[str, Any] | None = None,
    slsa_level: int = 2,
) -> CapsuleArtifact:
    """Build (but do not sign) a capsule artifact tarball at *out_path*."""

    src = Path(source_dir)
    if not src.is_dir():
        raise ValueError(f"source_dir is not a directory: {src}")

    payload_digest = compute_payload_digest(src)
    sbom_doc = sbom if sbom is not None else generate_sbom(src, extension_id=extension_id)
    provenance = build_provenance(
        source_ref=source_ref,
        builder_id=builder_id,
        build_params=build_params or {},
        artifact_digest=payload_digest,
        dependencies=dependencies,
        test_evidence=test_evidence,
        admission_verdict=admission_verdict,
        slsa_level=slsa_level,
    )

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w") as tar:
        _add_dir(tar, src, _PAYLOAD_PREFIX)
        _add_json(tar, "sbom.cdx.json", sbom_doc)
        _add_json(tar, "provenance.json", provenance.to_dict())
        _add_json(
            tar,
            "admission.json",
            admission_document or {"verdict": admission_verdict},
        )
        if preview_evidence is not None:
            _add_json(tar, "preview_evidence.json", preview_evidence)

    digest = compute_digest(out)
    return CapsuleArtifact(
        extension_id=extension_id,
        version=version,
        tar_path=str(out),
        digest=digest,
        provenance=provenance,
        admission_verdict=admission_verdict,
        sbom_present=True,
        preview_evidence_present=preview_evidence is not None,
    )


def read_capsule_member(tar_path: str | Path, member: str) -> dict[str, Any] | None:
    """Read a top-level JSON member from a capsule tarball, or ``None``."""

    with tarfile.open(tar_path, "r") as tar:
        try:
            fh = tar.extractfile(member)
        except KeyError:
            return None
        if fh is None:
            return None
        return json.loads(fh.read().decode("utf-8"))


def recompute_payload_digest_from_capsule(tar_path: str | Path) -> str:
    """Extract the ``payload/`` tree and recompute its deterministic digest."""

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        with tarfile.open(tar_path, "r") as tar:
            members = [
                m
                for m in tar.getmembers()
                if m.name.startswith(f"{_PAYLOAD_PREFIX}/") and m.isfile()
            ]
            for m in members:
                fh = tar.extractfile(m)
                if fh is None:
                    continue
                rel = m.name[len(_PAYLOAD_PREFIX) + 1 :]
                dest = tmp_path / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(fh.read())
        return compute_payload_digest(tmp_path)


def capsule_has_member(tar_path: str | Path, member: str) -> bool:
    with tarfile.open(tar_path, "r") as tar:
        return member in tar.getnames()
