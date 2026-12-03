#!/.venv/bin/python3
"""Verify a dibaso-framework release zip.

Checks:
 - required files are present (with optional top-level prefix normalization)
 - no banned path segments (node_modules, __pycache__, .git, …) at any depth
 - lockfiles are real (not placeholders)
 - compose file is parseable and has a services mapping
 - release notes reference v0.1.0 and don't present v13/v14 as current
 - component docs are present
"""

from __future__ import annotations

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
    """Return the common single top-level prefix directory, or '' if flat-root."""
    if not names:
        return ""
    first_segments = {n.split("/", 1)[0] for n in names if "/" in n}
    if len(first_segments) == 1:
        candidate = first_segments.pop()
        # It's a real prefix only if every entry starts with it
        if all(n == candidate or n.startswith(candidate + "/") for n in names):
            return candidate + "/"
    return ""


def _strip_prefix(name: str, prefix: str) -> str:
    if prefix and name.startswith(prefix):
        return name[len(prefix) :]
    return name


def validate_uv_lock(text: str) -> list[str]:
    errs: list[str] = []
    lowered = text.lower()
    if "bootstrap lockfile" in lowered or "placeholder" in lowered:
        errs.append("uv.lock is a placeholder/bootstrap file")
    if "[[package]]" not in text:
        errs.append("uv.lock does not contain resolved package entries")
    return errs


def validate_pnpm_lock(text: str) -> list[str]:
    errs: list[str] = []
    lowered = text.lower()
    if "bootstrap lockfile" in lowered or "placeholder" in lowered:
        errs.append("pnpm-lock.yaml is a placeholder/bootstrap file")
    try:
        data = yaml.safe_load(text)
    except Exception as exc:
        errs.append(f"pnpm-lock.yaml is invalid YAML: {exc}")
        return errs
    if not isinstance(data, dict) or not data.get("importers"):
        errs.append("pnpm-lock.yaml has no resolved importers")
    return errs


def validate_compose(text: str) -> list[str]:
    errs: list[str] = []
    try:
        data = yaml.safe_load(text)
    except Exception as exc:
        errs.append(f"compose/docker-compose.yml is invalid YAML: {exc}")
        return errs
    if (
        not isinstance(data, dict)
        or "services" not in data
        or not isinstance(data["services"], dict)
    ):
        errs.append("compose/docker-compose.yml missing top-level services mapping")
    return errs


def validate_release_notes(text: str) -> list[str]:
    """Check that release notes present v0.1.0 and don't lead with stale v13/v14 headings."""
    errs: list[str] = []
    if "v0.1.0" not in text:
        errs.append("RELEASE_NOTES.md does not mention v0.1.0")
    # Reject '## v13' or '## v14' as top-level headings (stale current-release labels)
    if re.search(r"^## v1[34]\b", text, re.MULTILINE):
        errs.append("RELEASE_NOTES.md still presents v13/v14 as current release headings")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("artifact", type=Path)
    args = ap.parse_args()

    with zipfile.ZipFile(args.artifact) as zf:
        raw_names = [n for n in zf.namelist() if not n.endswith("/")]

        # Detect and strip any single top-level prefix directory
        prefix = _detect_prefix(raw_names)
        names = [_strip_prefix(n, prefix) for n in raw_names]
        # Build a lookup from normalized name → raw name for reading entries
        norm_to_raw: dict[str, str] = dict(zip(names, raw_names, strict=True))

        missing = [r for r in REQUIRED if r not in names]
        bad = [n for n in names if is_banned(n)]

        errors: list[str] = []
        if missing:
            errors.append(f"Missing required files: {missing}")
        if bad:
            errors.append(f"Banned files present: {bad[:20]}{'...' if len(bad) > 20 else ''}")

        manifest = json.loads(zf.read(norm_to_raw["artifact-manifest.json"]).decode("utf-8"))
        manifest_count = manifest.get("included_files")
        if manifest_count is not None and manifest_count != len(names):
            errors.append(
                f"artifact-manifest.json included_files={manifest_count} but zip contains {len(names)} files"
            )

        errors.extend(validate_uv_lock(zf.read(norm_to_raw["uv.lock"]).decode("utf-8")))
        errors.extend(validate_pnpm_lock(zf.read(norm_to_raw["pnpm-lock.yaml"]).decode("utf-8")))
        errors.extend(
            validate_compose(zf.read(norm_to_raw["compose/docker-compose.yml"]).decode("utf-8"))
        )
        errors.extend(
            validate_release_notes(zf.read(norm_to_raw["RELEASE_NOTES.md"]).decode("utf-8"))
        )

        for required in REQUIRED_COMPONENT_DOCS:
            if required not in names:
                errors.append(f"Missing required component doc: {required}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: {args.artifact} ({len(names)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
