#!/usr/bin/env python3
"""Lint _devel/ (plan 110 P1): only YAML plans plus README.md, unique NNN_ prefixes not reused from
_devel/archive/, existing parent_plan/supersedes paths, known status values. Exit 1 on any violation."""

import re
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
DEVEL = REPO_ROOT / "_devel"
ALLOWED_STATUS = {
    "PROPOSED",
    "OPEN",
    "IN_PROGRESS",
    "DONE",
    "SUPERSEDED",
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


def _plans(directory: Path) -> list[Path]:
    return sorted(
        p for p in directory.glob("*") if p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
    )


def _violations() -> list[str]:
    out = []
    for child in sorted(DEVEL.iterdir()):
        if (
            child.is_file()
            and child.name != "README.md"
            and child.suffix.lower() not in {".yaml", ".yml"}
        ):
            out.append(
                f"NON_YAML_IN_DEVEL: {child.relative_to(REPO_ROOT)} — "
                f"only *.yaml plans allowed at _devel/ top level"
            )

    plans = _plans(DEVEL)
    seen_active: dict[str, Path] = {}
    for plan in plans:
        if m := PREFIX_RE.match(plan.name):
            first = seen_active.setdefault(m.group(1), plan)
            if first != plan:
                out.append(
                    f"DUPLICATE_PREFIX: {m.group(1)} appears in "
                    f"{first.relative_to(REPO_ROOT)} and {plan.relative_to(REPO_ROOT)}"
                )
    archived: dict[str, Path] = {}
    for plan in _plans(DEVEL / "archive"):
        if m := PREFIX_RE.match(plan.name):
            archived.setdefault(m.group(1), plan)
    for prefix, active in seen_active.items():
        if prefix in archived:
            out.append(
                f"PREFIX_REUSE: active {active.relative_to(REPO_ROOT)} reuses "
                f"prefix {prefix} already owned by archive "
                f"({archived[prefix].relative_to(REPO_ROOT)})"
            )

    for plan in plans:
        rel = plan.relative_to(REPO_ROOT)
        try:
            data = yaml.safe_load(plan.read_text()) or {}
        except yaml.YAMLError as exc:
            out.append(f"YAML_PARSE_ERROR: {rel}: {exc}")
            continue
        if not isinstance(data, dict):
            continue
        status = data.get("status")
        if status is not None and not isinstance(status, str):
            out.append(
                f"BAD_STATUS_TYPE: {rel} status must be a string, got {type(status).__name__}"
            )
        elif status is not None and status not in ALLOWED_STATUS:
            out.append(f"BAD_STATUS: {rel} status={status!r} (allowed: {sorted(ALLOWED_STATUS)})")
        for key in ("parent_plan", "supersedes"):
            val = data.get(key)
            for p in val if isinstance(val, list) else [val]:
                if isinstance(p, str) and p and not (REPO_ROOT / p).resolve().exists():
                    out.append(f"DANGLING_REF: {rel} {key}={p!r} does not exist")
    return out


def main() -> int:
    violations = _violations()
    if not violations:
        print(f"OK: _devel/ taxonomy clean ({len(list(DEVEL.glob('*.yaml')))} active plans)")
        return 0
    print("FAIL: _devel/ taxonomy violations:", *(f"  - {v}" for v in violations), sep="\n")
    return 1


if __name__ == "__main__":
    sys.exit(main())
