"""CycloneDX SBOM generation for capsule artifacts (plan 165 G3).

Prefers the real ``syft`` binary (CycloneDX JSON output). When ``syft`` is not
available we fall back to a deterministic, minimal CycloneDX document derived
from the declarative artifact files so the pipeline still produces a valid SBOM
shape offline. The deterministic fallback is clearly marked so verifiers and
operators can tell a real scan from a stub.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

_CYCLONEDX_VERSION = "1.5"


def syft_available() -> bool:
    return shutil.which("syft") is not None


def _file_components(source_dir: Path) -> list[dict[str, Any]]:
    components: list[dict[str, Any]] = []
    for path in sorted(source_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(source_dir).as_posix()
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        components.append(
            {
                "type": "file",
                "name": rel,
                "version": "0",
                "hashes": [{"alg": "SHA-256", "content": digest}],
            }
        )
    return components


def _deterministic_sbom(source_dir: Path, *, extension_id: str) -> dict[str, Any]:
    components = _file_components(source_dir)
    return {
        "bomFormat": "CycloneDX",
        "specVersion": _CYCLONEDX_VERSION,
        "version": 1,
        "metadata": {
            "component": {
                "type": "application",
                "name": extension_id,
                "version": "0",
            },
            "properties": [
                {"name": "dibaso:sbom_source", "value": "deterministic-fallback"},
            ],
        },
        "components": components,
    }


def generate_sbom(source_dir: str | Path, *, extension_id: str) -> dict[str, Any]:
    """Produce a CycloneDX SBOM dict for *source_dir*.

    Uses ``syft`` when present, otherwise a deterministic fallback.
    """

    src = Path(source_dir)
    if not src.is_dir():
        raise ValueError(f"source_dir is not a directory: {src}")

    if syft_available():
        try:
            proc = subprocess.run(
                ["syft", f"dir:{src}", "-o", "cyclonedx-json", "-q"],
                capture_output=True,
                text=True,
                timeout=180,
                check=True,
            )
            doc = json.loads(proc.stdout)
            doc.setdefault("metadata", {}).setdefault("properties", []).append(
                {"name": "dibaso:sbom_source", "value": "syft"}
            )
            return doc
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, json.JSONDecodeError):
            # Fall through to the deterministic fallback on any syft failure.
            pass

    return _deterministic_sbom(src, extension_id=extension_id)
