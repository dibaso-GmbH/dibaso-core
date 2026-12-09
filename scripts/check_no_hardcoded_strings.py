#!/usr/bin/env python3
"""Grep guard (plan 120 P5, 152 P3): English text in user-facing Svelte files that bypasses t(...).

Flags capitalised text nodes, aria-label/title/placeholder/alt values and multi-word string
literals. Opt out per line with `// i18n-ignore` or `<!-- i18n-ignore -->`.
Exit 0 clean, 1 suspect strings, 2 no files in scope.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCAN_GLOBS = (
    "apps/ui_shell/src/routes/**/*.svelte",
    "apps/ui_shell/src/lib/ui/*.svelte",
    "apps/ui_shell/src/lib/components/*.svelte",
    "packages/dibaso-chat/src/**/*.svelte",
    "packages/dibaso-grid/src/**/*.svelte",
    "packages/dibaso-ui-renderer/src/**/*.svelte",
)
SUSPECT_PATTERNS = [
    re.compile(r'(aria-label|title|placeholder|alt)\s*=\s*"([A-Z][a-zA-Z ,.!?\-]{3,})"'),
    re.compile(r">([A-Z][a-zA-Z ,.!?\-]{3,})<"),
    re.compile(r"['\"]([A-Z][a-z]+(?:\s[a-z]+){1,})['\"]"),
]
ALLOWED_WORDS = {
    "AG",
    "ID",
    "PK",
    "FK",
    "UI",
    "API",
    "URL",
    "JSON",
    "HTTP",
    "HTTPS",
    "OK",
    "GET",
    "POST",
    "PUT",
    "DELETE",
    "PATCH",
    "AppError",
    "EntityRegistration",
    "AliasService",
}


def is_suspect_line(line: str) -> str | None:
    """The suspect text, or None; a line already calling t( passes unless it also holds a bare capitalised literal."""
    if "i18n-ignore" in line:
        return None
    if (
        "t(" in line
        and "//" not in line.split("t(", 1)[0]
        and not re.findall(r'["\'](?!\$)[A-Z][a-z]{3,}', line)
    ):
        return None
    for pat in SUSPECT_PATTERNS:
        m = pat.search(line)
        if not m:
            continue
        text = m.group(len(m.groups()))
        words = re.findall(r"[A-Za-z]+", text)
        if (len(words) <= 1 and any(w in ALLOWED_WORDS for w in words)) or (
            " " not in text and len(text) < 5
        ):
            continue
        return text
    return None


def main() -> int:
    files = sorted({p for g in SCAN_GLOBS for p in REPO_ROOT.glob(g) if p.is_file()})
    if not files:
        print("[check-no-hardcoded] no Svelte files found in scan scope", file=sys.stderr)
        return 2
    failures = [
        (path, lineno, text, line.strip())
        for path in files
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if (text := is_suspect_line(line))
    ]
    if not failures:
        print(f"[check-no-hardcoded] clean ({len(files)} files scanned)")
        return 0
    print("[check-no-hardcoded] suspect hardcoded English strings:")
    for path, lineno, text, line in failures:
        print(f"  {path.relative_to(REPO_ROOT)}:{lineno}  -> {text!r}\n    | {line}")
    print(
        "\nFix: replace with t('ui.…')/$t('…') from the i18n runtime, or add "
        "`// i18n-ignore` (script) / `<!-- i18n-ignore -->` (template) "
        "to the offending line if the string is not user-visible."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
