#!/usr/bin/env python3
"""Compute / verify extension migration checksums (plan 165 A5).

Every structured ``artifacts.migrations[].checksum`` in an extension capsule
manifest must equal ``sha256:<hex>`` of the referenced SQL file. Released
migration files are immutable; a drift means the SQL was edited after release
and MUST fail activation.

Usage:
    # rewrite every manifest's checksums in place
    .venv/bin/python scripts/compute_extension_checksums.py

    # verify only (CI / pre-commit); exit 1 on any drift or missing file
    .venv/bin/python scripts/compute_extension_checksums.py --check

Discovery is capsule-driven: every ``examples/**/extension.manifest.json`` that
declares ``artifacts.migrations`` is scanned.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_EXAMPLES_ROOT = _REPO_ROOT / "examples"


def _sha256(path: Path) -> str:
    return f"sha256:{hashlib.sha256(path.read_bytes()).hexdigest()}"


def _manifests() -> list[Path]:
    return sorted(_EXAMPLES_ROOT.glob("**/extension.manifest.json"))


def _process(manifest_path: Path, *, check: bool) -> list[str]:
    """Return a list of problem strings (empty = OK). Writes in place unless check."""
    problems: list[str] = []
    manifest = json.loads(manifest_path.read_text("utf-8"))
    migrations = (manifest.get("artifacts") or {}).get("migrations")
    if not migrations:
        return problems

    changed = False
    for mig in migrations:
        rel = mig.get("path")
        if not rel:
            problems.append(f"{manifest_path}: migration {mig.get('id')} has no path")
            continue
        sql_path = manifest_path.parent / rel
        if not sql_path.is_file():
            problems.append(f"{manifest_path}: missing SQL file {rel}")
            continue
        actual = _sha256(sql_path)
        declared = mig.get("checksum")
        if declared != actual:
            if check:
                problems.append(
                    f"{manifest_path}: checksum drift for {mig.get('id')}: "
                    f"declared {declared} != actual {actual}"
                )
            else:
                mig["checksum"] = actual
                changed = True

    if changed and not check:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", "utf-8")
        print(f"[checksums] updated {manifest_path.relative_to(_REPO_ROOT)}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify checksums without rewriting; exit 1 on drift",
    )
    args = parser.parse_args()

    problems: list[str] = []
    for manifest_path in _manifests():
        problems.extend(_process(manifest_path, check=args.check))

    if problems:
        print("❌ Extension migration checksum problems:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("OK: extension migration checksums consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
