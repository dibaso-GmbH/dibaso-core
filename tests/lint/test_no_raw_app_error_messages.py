"""Plan 160 E3 — ban raw English messages passed into AppError.

``AppError`` must be constructed with a stable *code* and structured *meta*
only. A hardcoded string-literal message (positional second arg or
``message=`` keyword) bypasses the locale-aware envelope and is forbidden.

Passing a *variable* (e.g. ``exc.message``) is allowed because it is not a
hardcoded English literal; such re-wrapping is migrated separately.

An allowlist file (``app_error_raw_message_allowlist.txt``) carries legacy
cases pending migration; it must shrink to zero by plan 160 E7.
"""

from __future__ import annotations

import ast
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_ALLOWLIST_FILE = Path(__file__).resolve().parent / "app_error_raw_message_allowlist.txt"
_SCAN_ROOTS = ["libs", "apps"]


def _allowlist() -> set[str]:
    if not _ALLOWLIST_FILE.is_file():
        return set()
    return {
        line.strip()
        for line in _ALLOWLIST_FILE.read_text("utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    }


def _iter_py_files() -> list[Path]:
    files: list[Path] = []
    for root in _SCAN_ROOTS:
        base = _ROOT / root
        if base.is_dir():
            files.extend(p for p in base.rglob("*.py") if "__pycache__" not in p.parts)
    return files


def _raw_message_offenders(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text("utf-8"))
    except SyntaxError, UnicodeDecodeError:
        return []
    offenders: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = (
            func.id
            if isinstance(func, ast.Name)
            else (func.attr if isinstance(func, ast.Attribute) else None)
        )
        if name != "AppError":
            continue
        # positional message: second positional arg that is a string literal
        if (
            len(node.args) >= 2
            and isinstance(node.args[1], ast.Constant)
            and isinstance(node.args[1].value, str)
        ):
            offenders.append(f"{path.relative_to(_ROOT)}:{node.lineno}")
            continue
        for kw in node.keywords:
            if (
                kw.arg == "message"
                and isinstance(kw.value, ast.Constant)
                and isinstance(kw.value.value, str)
            ):
                offenders.append(f"{path.relative_to(_ROOT)}:{node.lineno}")
    return offenders


def test_no_raw_app_error_messages() -> None:
    allow = _allowlist()
    offenders: list[str] = []
    for path in _iter_py_files():
        offenders.extend(_raw_message_offenders(path))
    offenders = [o for o in offenders if o not in allow]
    assert not offenders, (
        "AppError must be raised with code + meta, not a hardcoded English "
        f"message. Offenders: {offenders}"
    )
