#!/usr/bin/env python3
"""Set (or with --check verify) artifacts.migrations[].checksum = sha256:<hex> of each SQL file in every
examples/**/extension.manifest.json (plan 165 A5). Released migrations are immutable: drift fails activation."""

import argparse
import hashlib
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _process(manifest_path: Path, check: bool) -> list[str]:
    """Problems found; rewrites the manifest in place unless check."""
    problems = []
    manifest = json.loads(manifest_path.read_text("utf-8"))
    migrations = (manifest.get("artifacts") or {}).get("migrations") or []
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
        actual = f"sha256:{hashlib.sha256(sql_path.read_bytes()).hexdigest()}"
        if mig.get("checksum") == actual:
            continue
        if check:
            problems.append(
                f"{manifest_path}: checksum drift for {mig.get('id')}: "
                f"declared {mig.get('checksum')} != actual {actual}"
            )
        else:
            mig["checksum"] = actual
            changed = True
    if changed:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", "utf-8")
        print(f"[checksums] updated {manifest_path.relative_to(REPO_ROOT)}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify only; exit 1 on drift")
    args = parser.parse_args()
    problems = [
        p
        for manifest in sorted((REPO_ROOT / "examples").glob("**/extension.manifest.json"))
        for p in _process(manifest, args.check)
    ]
    if problems:
        print(
            "❌ Extension migration checksum problems:", *(f"  - {p}" for p in problems), sep="\n"
        )
        return 1
    print("OK: extension migration checksums consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
