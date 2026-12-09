#!/usr/bin/env python3
"""Exit 1 if a README's **Last reviewed:** date predates its last git commit; --fix rewrites those dates."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATE_RE = re.compile(r"\*\*Last reviewed:\*\*\s*(\d{4}-\d{2}-\d{2})")
SKIP_SEGMENTS = {".venv", ".git", "node_modules", "target", "dist", "build"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="Rewrite stale dates")
    args = parser.parse_args()

    stale: list[tuple[Path, str]] = []
    for readme in sorted(REPO_ROOT.rglob("README.md")):
        rel = readme.relative_to(REPO_ROOT)
        if any(seg in SKIP_SEGMENTS for seg in rel.parts):
            continue
        m = DATE_RE.search(readme.read_text(encoding="utf-8"))
        if not m:
            continue
        actual = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(readme)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if actual and m.group(1) < actual:
            print(f"STALE: {rel} (recorded {m.group(1)}, last commit {actual})")
            stale.append((readme, actual))

    if not stale:
        print("All README 'Last reviewed' dates are current.")
        return 0
    if not args.fix:
        print(f"\n{len(stale)} README(s) stale. Re-run with --fix to update.")
        return 1
    for readme, actual in stale:
        text = DATE_RE.sub(
            f"**Last reviewed:** {actual}", readme.read_text(encoding="utf-8"), count=1
        )
        readme.write_text(text, encoding="utf-8")
    print(f"Updated {len(stale)} README(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
