#!/usr/bin/env python3
"""Fail CI on two APIRouter(prefix=...) declarations with the same prefix under apps/ and libs/.

A line carrying `# allowed-prefix-dup` is exempt. Complements the runtime guard in
dibaso_ui_runtime.collision_guard. Exit 0 clean, 1 duplicates, 2 script error.
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PREFIX_RE = re.compile(r"""APIRouter\([^)]*prefix\s*=\s*["']([^"']+)["']""")
ALLOW_MARK = "# allowed-prefix-dup"


def main() -> int:
    seen: dict[str, list[tuple[Path, int, str]]] = defaultdict(list)
    for top in ("apps", "libs"):
        for path in (REPO_ROOT / top).rglob("*.py"):
            if "__pycache__" in path.parts or ".venv" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError, UnicodeDecodeError:
                continue
            for lineno, line in enumerate(text.splitlines(), 1):
                m = PREFIX_RE.search(line)
                if m and ALLOW_MARK not in line:
                    seen[m.group(1)].append((path, lineno, line.strip()))

    failures = {k: v for k, v in seen.items() if len(v) > 1}
    if not failures:
        routers = sum(len(v) for v in seen.values())
        print(f"[check-router-prefixes] clean ({routers} routers across {len(seen)} prefixes)")
        return 0
    print("[check-router-prefixes] duplicate APIRouter(prefix=...) declarations:")
    for prefix, occurrences in sorted(failures.items()):
        print(f"  prefix={prefix!r}:")
        for path, lineno, line in occurrences:
            print(f"    {path.relative_to(REPO_ROOT)}:{lineno}  | {line}")
    print(
        "\nFix: consolidate the routers, or add `# allowed-prefix-dup` "
        "to one of the lines with a comment explaining why (e.g. "
        "feature-flag rollback path)."
    )
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"[check-router-prefixes] script error: {e}", file=sys.stderr)
        sys.exit(2)
