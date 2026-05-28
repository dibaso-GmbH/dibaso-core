#!/usr/bin/env python3
"""Generate PROJECT_MAP.md — an AST-derived index of every .py file.

For each Python module under the repo, emits its one-line module
docstring (preferred) or a short heuristic listing of top-level
defined classes/functions. Intended for use by agents and contributors
to navigate the repository without grepping.

Run from the repo root::

    .venv/bin/python3 scripts/generate_project_map.py

Idempotent: rewrites PROJECT_MAP.md from scratch each run.
"""
from __future__ import annotations

import ast
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = REPO_ROOT / "PROJECT_MAP.md"

SKIP_DIR_SEGMENTS = {".venv", ".git", "__pycache__", "node_modules", "target", "dist", "build"}


def _describe(path: Path) -> str:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return "_(could not parse)_"
    docstring = ast.get_docstring(tree)
    if docstring:
        return docstring.strip().splitlines()[0]
    names: list[str] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.append(node.name)
            if len(names) >= 5:
                break
    if names:
        return "Defines: " + ", ".join(names)
    return "_(no module docstring or top-level definitions)_"


def main() -> int:
    lines: list[str] = [
        "# Dibaso Core — Project Map",
        "",
        "Auto-generated AST-derived index of every Python module. Run",
        "`scripts/generate_project_map.py` to refresh.",
        "",
    ]
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIR_SEGMENTS]
        py_files = sorted(f for f in files if f.endswith(".py"))
        if not py_files:
            continue
        rel = Path(root).relative_to(REPO_ROOT)
        lines.append(f"## `{rel}`" if str(rel) != "." else "## `<repo root>`")
        lines.append("")
        for py in py_files:
            desc = _describe(Path(root) / py)
            lines.append(f"- **`{py}`** — {desc}")
        lines.append("")
    OUTPUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
