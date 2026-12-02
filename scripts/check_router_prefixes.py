#!/usr/bin/env python3
"""Plan 120 P7 — guard against duplicate FastAPI router prefixes.

Scans every Python file under ``apps/`` and ``libs/`` for
``APIRouter(prefix="...")`` declarations. Two routers with the same
prefix are flagged unless the line carries an explicit
``# allowed-prefix-dup`` annotation.

This complements ``dibaso_ui_runtime.collision_guard`` (plan 120 P1),
which runs at runtime: this lint runs in CI and catches collisions
*before* a deploy. Together they prevent the historical accident of
two routers silently shadowing each other.

Exit codes:
  0 — no duplicate prefixes
  1 — at least one duplicate prefix detected
  2 — script self-error
"""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ("apps", "libs")

PREFIX_RE = re.compile(r"""APIRouter\([^)]*prefix\s*=\s*["']([^"']+)["']""")
ALLOW_MARK = "# allowed-prefix-dup"


def main() -> int:
    seen: dict[str, list[tuple[Path, int, str]]] = defaultdict(list)
    for top in SCAN_DIRS:
        root = REPO_ROOT / top
        if not root.is_dir():
            continue
        for path in root.rglob("*.py"):
            if "__pycache__" in path.parts or ".venv" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError, UnicodeDecodeError:
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                m = PREFIX_RE.search(line)
                if not m:
                    continue
                if ALLOW_MARK in line:
                    continue
                seen[m.group(1)].append((path, lineno, line.strip()))

    failures = {k: v for k, v in seen.items() if len(v) > 1}
    if not failures:
        print(
            f"[check-router-prefixes] clean ({sum(len(v) for v in seen.values())} routers across {len(seen)} prefixes)"
        )
        return 0

    print("[check-router-prefixes] duplicate APIRouter(prefix=...) declarations:")
    for prefix, occurrences in sorted(failures.items()):
        print(f"  prefix={prefix!r}:")
        for path, lineno, line in occurrences:
            rel = path.relative_to(REPO_ROOT)
            print(f"    {rel}:{lineno}  | {line}")
    print()
    print(
        "Fix: consolidate the routers, or add `# allowed-prefix-dup` "
        "to one of the lines with a comment explaining why (e.g. "
        "feature-flag rollback path)."
    )
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # pragma: no cover
        print(f"[check-router-prefixes] script error: {e}", file=sys.stderr)
        sys.exit(2)
