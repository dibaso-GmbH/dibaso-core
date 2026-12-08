#!/.venv/bin/python3
"""Fail unless uv.lock and pnpm-lock.yaml in the working directory are real resolved lockfiles."""

import sys
import tomllib
from pathlib import Path

import yaml


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    raise SystemExit(1)


def _read(path: Path, regenerate: str) -> str:
    if not path.exists():
        fail(f"Missing {path}")
    text = path.read_text(encoding="utf-8")
    if "bootstrap lockfile" in text.lower() or "placeholder" in text.lower():
        fail(f"{path} is a placeholder/bootstrap file; regenerate with {regenerate}.")
    return text


def check_uv_lock() -> None:
    text = _read(Path("uv.lock"), "`uv lock` in a connected Python 3.14 environment")
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        fail(f"uv.lock is not valid TOML: {exc}")
    if "[[package]]" not in text and not data.get("package"):
        fail("uv.lock does not contain any resolved package entries.")
    if not data.get("requires-python"):
        fail("uv.lock missing requires-python.")
    print("OK: uv.lock looks like a real resolved lockfile")


def check_pnpm_lock() -> None:
    text = _read(Path("pnpm-lock.yaml"), "`pnpm install` in a connected environment")
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        fail(f"pnpm-lock.yaml is not valid YAML: {exc}")
    if not isinstance(data, dict):
        fail("pnpm-lock.yaml did not parse to a mapping.")
    if not isinstance(data.get("importers"), dict) or not data["importers"]:
        fail("pnpm-lock.yaml has no resolved workspace importers.")
    print("OK: pnpm-lock.yaml looks like a real resolved lockfile")


if __name__ == "__main__":
    check_uv_lock()
    check_pnpm_lock()
    print("Lockfiles validated successfully")
