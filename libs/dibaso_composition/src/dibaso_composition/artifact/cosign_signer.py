"""Cosign (Sigstore) signing/verification for capsule artifacts (plan 165 G3)."""

import os
import shutil
import subprocess
from pathlib import Path


def cosign_available() -> bool:
    return shutil.which("cosign") is not None


def _env(password: str | None) -> dict[str, str]:
    env = dict(os.environ)
    env["COSIGN_PASSWORD"] = "" if password is None else password
    return env


def cosign_generate_keypair(out_dir: str | Path, *, password: str = "") -> tuple[Path, Path]:
    """Generate an unencrypted-by-default cosign key-pair in *out_dir*."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["cosign", "generate-key-pair"],
        cwd=out,
        env=_env(password),
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return out / "cosign.key", out / "cosign.pub"


def cosign_sign_blob(
    key_path: str | Path,
    blob_path: str | Path,
    *,
    password: str = "",
) -> str:
    """Sign *blob_path* with the cosign private key, returning the base64 signature."""

    proc = subprocess.run(
        [
            "cosign",
            "sign-blob",
            "--key",
            str(key_path),
            "--yes",
            "--tlog-upload=false",
            str(blob_path),
        ],
        env=_env(password),
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    return proc.stdout.strip()


def cosign_verify_blob(
    pub_key_path: str | Path,
    signature_b64: str,
    blob_path: str | Path,
) -> bool:
    """Verify *blob_path* against *signature_b64* using the cosign public key."""

    proc = subprocess.run(
        [
            "cosign",
            "verify-blob",
            "--key",
            str(pub_key_path),
            "--signature",
            signature_b64,
            "--insecure-ignore-tlog=true",
            str(blob_path),
        ],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return proc.returncode == 0
