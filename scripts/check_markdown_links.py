#!/.venv/bin/python3
"""Exit 1 on relative markdown links that point to missing files.

.venv/bin/python3 scripts/check_markdown_links.py [--root <dir>]
"""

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
LINK_RE = re.compile(r"\[(?P<text>[^\]]*)\]\((?P<target>[^)]+)\)")


def check_links(root: Path) -> list[tuple[Path, int, str, str]]:
    """(file, line, link text, target) per broken local link."""
    broken = []
    for md_file in sorted(root.rglob("*.md")):
        if EXCLUDE_DIRS.intersection(md_file.relative_to(root).parts):
            continue
        lines = md_file.read_text(encoding="utf-8", errors="replace").splitlines()
        for lineno, line in enumerate(lines, start=1):
            for m in LINK_RE.finditer(line):
                target = m.group("target").strip()
                if target.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                    continue
                path = target.split("#")[0]
                if path and not (md_file.parent / path).resolve().exists():
                    broken.append((md_file, lineno, m.group("text"), target))
    return broken


def main() -> int:
    parser = argparse.ArgumentParser(description="Check local markdown links")
    parser.add_argument("--root", type=Path, default=Path("."), help="Repository root")
    root = parser.parse_args().root.resolve()
    broken = check_links(root)
    if not broken:
        print("✅ All local markdown links are valid.")
        return 0
    print(f"❌ Found {len(broken)} broken markdown link(s):\n")
    for filepath, lineno, link_text, target in broken:
        print(f"  {filepath.relative_to(root)}:{lineno}: [{link_text}]({target})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
