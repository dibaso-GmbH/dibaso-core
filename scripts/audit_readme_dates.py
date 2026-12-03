#!/usr/bin/env python3
"""Audit and optionally refresh ``Last reviewed:`` dates in README files.

By default runs in --check mode: prints README files whose
``Last reviewed:`` line is older than the most recent git commit that
modified that README. Exits non-zero if any are stale.

With ``--fix``, updates the date in each stale README to the date of
its last git commit.

Usage::

    .venv/bin/python3 scripts/audit_readme_dates.py
    .venv/bin/python3 scripts/audit_readme_dates.py --fix
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DATE_RE = re.compile(r"\*\*Last reviewed:\*\*\s*(\d{4}-\d{2}-\d{2})")
SKIP_SEGMENTS = {".venv", ".git", "node_modules", "target", "dist", "build"}


def _git_last_commit_date(path: Path) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", str(path)],
            cwd=REPO_ROOT,
            text=True,
        ).strip()
        return out or None
    except subprocess.CalledProcessError:
        return None


def _iter_readmes() -> list[Path]:
    result: list[Path] = []
    for p in REPO_ROOT.rglob("README.md"):
        if any(seg in SKIP_SEGMENTS for seg in p.relative_to(REPO_ROOT).parts):
            continue
        result.append(p)
    return sorted(result)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fix", action="store_true", help="Rewrite stale dates")
    args = parser.parse_args()

    stale: list[tuple[Path, str, str]] = []
    for readme in _iter_readmes():
        text = readme.read_text(encoding="utf-8")
        m = DATE_RE.search(text)
        if not m:
            continue
        recorded = m.group(1)
        actual = _git_last_commit_date(readme)
        if not actual:
            continue
        if recorded < actual:
            stale.append((readme, recorded, actual))

    if not stale:
        print("All README 'Last reviewed' dates are current.")
        return 0

    for readme, recorded, actual in stale:
        rel = readme.relative_to(REPO_ROOT)
        print(f"STALE: {rel} (recorded {recorded}, last commit {actual})")
        if args.fix:
            text = readme.read_text(encoding="utf-8")
            text = DATE_RE.sub(f"**Last reviewed:** {actual}", text, count=1)
            readme.write_text(text, encoding="utf-8")

    if args.fix:
        print(f"Updated {len(stale)} README(s).")
        return 0
    print(f"\n{len(stale)} README(s) stale. Re-run with --fix to update.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
