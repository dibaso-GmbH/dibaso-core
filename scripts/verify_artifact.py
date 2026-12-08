#!/.venv/bin/python3
"""Verify a release zip: required files and docs, no banned paths, manifest count, real lockfiles, compose services, v0.1.0 notes."""

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

import yaml
from _release_common import is_banned

REQUIRED = [
    "README.md",
    "LICENSE",
    "NOTICE",
    "RELEASE_NOTES.md",
    "artifact-manifest.json",
    "pyproject.toml",
    "package.json",
    "pnpm-workspace.yaml",
    "uv.lock",
    "pnpm-lock.yaml",
    "compose/docker-compose.yml",
]
REQUIRED_COMPONENT_DOCS = [
    "apps/core_api/README.md",
    "apps/agent_api/README.md",
    "apps/mcp_server/README.md",
    "apps/ui_shell/README.md",
    "libs/dibaso_common/README.md",
    "libs/dibaso_composition/README.md",
]


def _detect_prefix(names: list[str]) -> str:
    """The single top-level directory all entries share, with trailing slash, or ''."""
    first_segments = {n.split("/", 1)[0] for n in names if "/" in n}
    if len(first_segments) == 1:
        candidate = first_segments.pop()
        if all(n == candidate or n.startswith(candidate + "/") for n in names):
            return candidate + "/"
    return ""


def _placeholder(name: str, text: str) -> list[str]:
    lowered = text.lower()
    if "bootstrap lockfile" in lowered or "placeholder" in lowered:
        return [f"{name} is a placeholder/bootstrap file"]
    return []


def validate_uv_lock(text: str) -> list[str]:
    errs = _placeholder("uv.lock", text)
    if "[[package]]" not in text:
        errs.append("uv.lock does not contain resolved package entries")
    return errs


def validate_pnpm_lock(text: str) -> list[str]:
    errs = _placeholder("pnpm-lock.yaml", text)
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [*errs, f"pnpm-lock.yaml is invalid YAML: {exc}"]
    if not isinstance(data, dict) or not data.get("importers"):
        errs.append("pnpm-lock.yaml has no resolved importers")
    return errs


def validate_compose(text: str) -> list[str]:
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return [f"compose/docker-compose.yml is invalid YAML: {exc}"]
    if not isinstance(data, dict) or not isinstance(data.get("services"), dict):
        return ["compose/docker-compose.yml missing top-level services mapping"]
    return []


def validate_release_notes(text: str) -> list[str]:
    errs = [] if "v0.1.0" in text else ["RELEASE_NOTES.md does not mention v0.1.0"]
    if re.search(r"^## v1[34]\b", text, re.MULTILINE):
        errs.append("RELEASE_NOTES.md still presents v13/v14 as current release headings")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("artifact", type=Path)
    args = ap.parse_args()

    with zipfile.ZipFile(args.artifact) as zf:
        raw_names = [n for n in zf.namelist() if not n.endswith("/")]
        prefix = _detect_prefix(raw_names)
        names = [n.removeprefix(prefix) for n in raw_names]
        raw = dict(zip(names, raw_names, strict=True))

        def read(name: str) -> str:
            return zf.read(raw[name]).decode("utf-8")

        errors: list[str] = []
        missing = [r for r in REQUIRED if r not in names]
        bad = [n for n in names if is_banned(n)]
        if missing:
            errors.append(f"Missing required files: {missing}")
        if bad:
            errors.append(f"Banned files present: {bad[:20]}{'...' if len(bad) > 20 else ''}")
        manifest_count = json.loads(read("artifact-manifest.json")).get("included_files")
        if manifest_count is not None and manifest_count != len(names):
            errors.append(
                f"artifact-manifest.json included_files={manifest_count} but zip contains {len(names)} files"
            )
        errors += validate_uv_lock(read("uv.lock"))
        errors += validate_pnpm_lock(read("pnpm-lock.yaml"))
        errors += validate_compose(read("compose/docker-compose.yml"))
        errors += validate_release_notes(read("RELEASE_NOTES.md"))
        errors += [
            f"Missing required component doc: {d}"
            for d in REQUIRED_COMPONENT_DOCS
            if d not in names
        ]

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"OK: {args.artifact} ({len(names)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
