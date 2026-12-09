#!/usr/bin/env python3
"""Rewrite PROJECT_MAP.md: every Python module with its docstring's first line or its first top-level names."""

import ast
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = REPO_ROOT / "PROJECT_MAP.md"
SKIP_DIRS = {".claude", ".venv", ".git", "__pycache__", "node_modules", "target", "dist", "build"}


def _describe(path: Path) -> str:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError, UnicodeDecodeError:
        return "_(could not parse)_"
    if docstring := ast.get_docstring(tree):
        return docstring.strip().splitlines()[0]
    defs = ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
    names = [n.name for n in tree.body if isinstance(n, defs)][:5]
    return (
        f"Defines: {', '.join(names)}"
        if names
        else "_(no module docstring or top-level definitions)_"
    )


lines = [
    "# Dibaso Core — Project Map",
    "",
    "Auto-generated AST-derived index of every Python module. Run",
    "`scripts/generate_project_map.py` to refresh.",
    "",
]
for root, dirs, files in os.walk(REPO_ROOT):
    dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
    py_files = sorted(f for f in files if f.endswith(".py"))
    if py_files:
        rel = Path(root).relative_to(REPO_ROOT)
        lines.append("## `<repo root>`" if str(rel) == "." else f"## `{rel}`")
        lines += ["", *(f"- **`{py}`** — {_describe(Path(root) / py)}" for py in py_files), ""]
OUTPUT.write_text("\n".join(lines), encoding="utf-8")
print(f"Wrote {OUTPUT.relative_to(REPO_ROOT)}")
