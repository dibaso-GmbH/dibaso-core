#!/.venv/bin/python3
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import yaml

UV_LOCK = Path("uv.lock")
PNPM_LOCK = Path("pnpm-lock.yaml")


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(1)


def check_uv_lock() -> None:
    if not UV_LOCK.exists():
        fail("Missing uv.lock")
    text = UV_LOCK.read_text(encoding="utf-8")
    if "bootstrap lockfile" in text.lower() or "placeholder" in text.lower():
        fail(
            "uv.lock is a placeholder/bootstrap file; regenerate with `uv lock` in a connected Python 3.14 environment."
        )
    try:
        data = tomllib.loads(text)
    except Exception as exc:
        fail(f"uv.lock is not valid TOML: {exc}")
    # Heuristic for real uv lockfiles: package tables must exist.
    if "[[package]]" not in text and not data.get("package"):
        fail("uv.lock does not contain any resolved package entries.")
    if not data.get("requires-python"):
        fail("uv.lock missing requires-python.")
    print("OK: uv.lock looks like a real resolved lockfile")


def check_pnpm_lock() -> None:
    if not PNPM_LOCK.exists():
        fail("Missing pnpm-lock.yaml")
    text = PNPM_LOCK.read_text(encoding="utf-8")
    if "bootstrap lockfile" in text.lower() or "placeholder" in text.lower():
        fail(
            "pnpm-lock.yaml is a placeholder/bootstrap file; regenerate with `pnpm install` in a connected environment."
        )
    try:
        data = yaml.safe_load(text)
    except Exception as exc:
        fail(f"pnpm-lock.yaml is not valid YAML: {exc}")
    if not isinstance(data, dict):
        fail("pnpm-lock.yaml did not parse to a mapping.")
    if "importers" not in data or not isinstance(data["importers"], dict) or not data["importers"]:
        fail("pnpm-lock.yaml has no resolved workspace importers.")
    print("OK: pnpm-lock.yaml looks like a real resolved lockfile")


def main() -> int:
    check_uv_lock()
    check_pnpm_lock()
    print("Lockfiles validated successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
