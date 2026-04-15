#!/.venv/bin/python3
"""Check local markdown links for broken references.

Scans all .md files under the repo root (excluding _archive, node_modules,
target, .git) and verifies that relative markdown links point to existing
files.  Prints broken links and exits non-zero if any are found.

Usage:
    .venv/bin/python3 scripts/check_markdown_links.py [--root <dir>]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

EXCLUDE_DIRS = {
    "_archive",
    "_devel",
    "node_modules",
    "target",
    ".git",
    "__pycache__",
    ".venv",
    "dist",
}

# Match markdown links: [text](target)
# Ignore external URLs (http/https/mailto), anchors-only (#...), and images
LINK_RE = re.compile(
    r"\[(?P<text>[^\]]*)\]"     # [text]
    r"\((?P<target>[^)]+)\)",   # (target)
)


def is_local(target: str) -> bool:
    """Return True if the link target is a local relative path."""
    if target.startswith(("http://", "https://", "mailto:", "tel:")):
        return False
    if target.startswith("#"):
        return False
    return True


def strip_anchor(target: str) -> str:
    """Remove #fragment from a link target."""
    return target.split("#")[0]


def collect_md_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for p in root.rglob("*.md"):
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        files.append(p)
    return sorted(files)


def check_links(root: Path) -> list[tuple[Path, int, str, str]]:
    """Return list of (file, line, link_text, target) for broken links."""
    broken: list[tuple[Path, int, str, str]] = []
    md_files = collect_md_files(root)

    for md_file in md_files:
        text = md_file.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for m in LINK_RE.finditer(line):
                target = m.group("target").strip()
                if not is_local(target):
                    continue
                path_part = strip_anchor(target)
                if not path_part:
                    continue  # anchor-only after stripping
                # Resolve relative to the file's parent directory
                resolved = (md_file.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append((md_file, lineno, m.group("text"), target))
    return broken


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local markdown links")
    parser.add_argument(
        "--root", type=Path, default=Path("."), help="Repository root"
    )
    args = parser.parse_args()
    root = args.root.resolve()

    broken = check_links(root)
    if not broken:
        print("✅ All local markdown links are valid.")
        return 0

    print(f"❌ Found {len(broken)} broken markdown link(s):\n")
    for filepath, lineno, link_text, target in broken:
        rel = filepath.relative_to(root)
        print(f"  {rel}:{lineno}: [{link_text}]({target})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
