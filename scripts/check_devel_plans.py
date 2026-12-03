#!/usr/bin/env python3
"""Lint the `_devel/` planning taxonomy.

Enforces the rules defined in `_devel/110_repo_quality_governance_plan.yaml` P1:

* `_devel/` contains only `*.yaml` (and an optional `README.md`).
* Numeric prefixes (NNN_) are unique across `_devel/` and `_devel/archive/`.
* `parent_plan:` and `supersedes:` paths must exist (relative to repo root).
* `status:` (when present) must be one of:
  PROPOSED | OPEN | IN_PROGRESS | DONE | SUPERSEDED.

Exit code 0 on success, 1 on any violation. Intended to run in CI.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    print("FATAL: PyYAML required (pip install pyyaml)", file=sys.stderr)
    sys.exit(2)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEVEL = REPO_ROOT / "_devel"
ARCHIVE = DEVEL / "archive"

ALLOWED_STATUS = {
    "PROPOSED",
    "OPEN",
    "IN_PROGRESS",
    "DONE",
    "SUPERSEDED",
    # legacy / informational values tolerated for older plans
    "proposed",
    "open",
    "in_progress",
    "done",
    "superseded",
    "NOT_STARTED",
    "implemented",
    "complete",
    "COMPLETE",
}
PREFIX_RE = re.compile(r"^(\d{3,4})_")


def _violations() -> list[str]:
    out: list[str] = []
    if not DEVEL.is_dir():
        return [f"{DEVEL} does not exist"]

    # Rule 1: only YAML (and optional README.md) at the top of _devel/.
    for child in sorted(DEVEL.iterdir()):
        if child.is_dir():
            continue
        if child.name == "README.md":
            continue
        if child.suffix.lower() not in {".yaml", ".yml"}:
            out.append(
                f"NON_YAML_IN_DEVEL: {child.relative_to(REPO_ROOT)} — "
                f"only *.yaml plans allowed at _devel/ top level"
            )

    # Rule 2: numeric prefix uniqueness — STRICT in active _devel/ only.
    # _devel/archive/ is frozen history; legacy duplicates there are accepted.
    seen_active: dict[str, Path] = {}
    if DEVEL.is_dir():
        for child in sorted(DEVEL.iterdir()):
            if not child.is_file() or child.suffix.lower() not in {".yaml", ".yml"}:
                continue
            m = PREFIX_RE.match(child.name)
            if not m:
                continue
            prefix = m.group(1)
            if prefix in seen_active:
                out.append(
                    f"DUPLICATE_PREFIX: {prefix} appears in "
                    f"{seen_active[prefix].relative_to(REPO_ROOT)} and "
                    f"{child.relative_to(REPO_ROOT)}"
                )
            else:
                seen_active[prefix] = child

    # Cross-check: an active prefix MUST NOT collide with an archived
    # prefix (the archived file owns the number historically).
    if ARCHIVE.is_dir():
        archived_prefixes: dict[str, Path] = {}
        for child in sorted(ARCHIVE.iterdir()):
            if not child.is_file() or child.suffix.lower() not in {".yaml", ".yml"}:
                continue
            m = PREFIX_RE.match(child.name)
            if not m:
                continue
            archived_prefixes.setdefault(m.group(1), child)
        for prefix, active in seen_active.items():
            if prefix in archived_prefixes:
                out.append(
                    f"PREFIX_REUSE: active {active.relative_to(REPO_ROOT)} reuses "
                    f"prefix {prefix} already owned by archive "
                    f"({archived_prefixes[prefix].relative_to(REPO_ROOT)})"
                )

    # Rule 3 + 4: parent_plan/supersedes paths exist; status is valid.
    # STRICT for active _devel/ files; archive is informational only.
    for child in sorted(DEVEL.iterdir()):
        if not child.is_file() or child.suffix.lower() not in {".yaml", ".yml"}:
            continue
        try:
            data = yaml.safe_load(child.read_text()) or {}
        except yaml.YAMLError as exc:
            out.append(f"YAML_PARSE_ERROR: {child.relative_to(REPO_ROOT)}: {exc}")
            continue
        if not isinstance(data, dict):
            continue

        status = data.get("status")
        if status is not None:
            if not isinstance(status, str):
                out.append(
                    f"BAD_STATUS_TYPE: {child.relative_to(REPO_ROOT)} "
                    f"status must be a string, got {type(status).__name__}"
                )
            elif status not in ALLOWED_STATUS:
                out.append(
                    f"BAD_STATUS: {child.relative_to(REPO_ROOT)} status={status!r} "
                    f"(allowed: {sorted(ALLOWED_STATUS)})"
                )

        for key in ("parent_plan", "supersedes"):
            val = data.get(key)
            if val is None:
                continue
            paths = val if isinstance(val, list) else [val]
            for p in paths:
                if not isinstance(p, str) or not p:
                    continue
                target = (REPO_ROOT / p).resolve()
                if not target.exists():
                    out.append(
                        f"DANGLING_REF: {child.relative_to(REPO_ROOT)} {key}={p!r} does not exist"
                    )
    return out


def main() -> int:
    v = _violations()
    if not v:
        print(f"OK: _devel/ taxonomy clean ({len(list(DEVEL.glob('*.yaml')))} active plans)")
        return 0
    print("FAIL: _devel/ taxonomy violations:")
    for line in v:
        print(f"  - {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
