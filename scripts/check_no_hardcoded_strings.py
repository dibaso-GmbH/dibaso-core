#!/usr/bin/env python3
"""Plan 120 P5 — grep guard against hardcoded English in UI components.

Scans ``apps/ui_shell/src/lib/ui/*.svelte`` for English text nodes that
did not pass through the ``t(...)`` localisation helper. The check is
deliberately conservative: it flags only obviously-translatable text
(English words of >=3 letters appearing in static template positions or
inside attribute values like ``aria-label``, ``alt``, ``title``,
``placeholder``, plus thrown / assigned string literals in ``<script>``
blocks that look like user-visible sentences).

Per-line opt-out: append ``// i18n-ignore`` (script) or
``<!-- i18n-ignore -->`` (template) on the same line.

Files skipped wholesale:
  * ``i18n.ts`` itself.
  * ``*.test.ts`` / ``*.spec.ts``.
  * ``DirtyStateGuard.svelte`` confirm() prompt (uses tSync inside
    module script; greps as raw string but is correctly localised).

Exit codes:
  0 — clean
  1 — at least one suspect string detected
  2 — script self-error (e.g. directory missing)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Plan 152 P3 — the scanner covers every user-facing Svelte surface, not just
# the legacy lib/ui directory. Scope globs are resolved relative to REPO_ROOT.
SCAN_GLOBS = (
    "apps/ui_shell/src/routes/**/*.svelte",
    "apps/ui_shell/src/lib/ui/*.svelte",
    "apps/ui_shell/src/lib/components/*.svelte",
    "packages/dibaso-chat/src/**/*.svelte",
    "packages/dibaso-grid/src/**/*.svelte",
    "packages/dibaso-ui-renderer/src/**/*.svelte",
)

# Back-compat alias used by older callers / tests.
SCAN_DIR = REPO_ROOT / "apps" / "ui_shell" / "src" / "lib" / "ui"

# Allowlist of paths we never scan.
SKIP_FILES = {"i18n.ts"}

# A "suspect" line contains: an English word of >=4 letters, no t( call,
# no // i18n-ignore comment, and lives inside one of:
#   * a Svelte template text node:      `>Reset to defaults<`
#   * a localizable attribute:           aria-label="Move up"
#   * a string literal assignment:       error = 'New value is required';
SUSPECT_PATTERNS = [
    # Attribute values: aria-label="...", title="...", placeholder="...", alt="..."
    re.compile(r'(aria-label|title|placeholder|alt)\s*=\s*"([A-Z][a-zA-Z ,.!?\-]{3,})"'),
    # Template text node: `>Some Text<` (>=4 chars, starts with capital).
    re.compile(r">([A-Z][a-zA-Z ,.!?\-]{3,})<"),
    # JS/TS string literals starting with a capital and >=2 words.
    re.compile(r"['\"]([A-Z][a-z]+(?:\s[a-z]+){1,})['\"]"),
]

# Words that are not translatable (proper nouns, abbreviations, etc.).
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
    "AliasService",  # type names
}


def is_suspect_line(line: str) -> str | None:
    if "i18n-ignore" in line:
        return None
    if "t(" in line and "//" not in line.split("t(", 1)[0]:
        # Likely already calling t(...). Heuristic: if the line uses t() and
        # also has a raw English string, flag — otherwise skip.
        bare = re.findall(r'["\'](?!\$)[A-Z][a-z]{3,}', line)
        if not bare:
            return None
    for pat in SUSPECT_PATTERNS:
        m = pat.search(line)
        if not m:
            continue
        text = m.group(len(m.groups()))  # last group is the captured text
        # Skip known-good single words.
        words = re.findall(r"[A-Za-z]+", text)
        if any(w in ALLOWED_WORDS for w in words) and len(words) <= 1:
            continue
        # Skip if it's clearly an identifier (no spaces, fewer than 5 chars).
        if " " not in text and len(text) < 5:
            continue
        return text
    return None


def _iter_scan_files() -> list[Path]:
    """Resolve every Svelte file in the P3 scan scope (deduped, sorted)."""
    seen: set[Path] = set()
    for glob in SCAN_GLOBS:
        for path in REPO_ROOT.glob(glob):
            if path.is_file() and path.suffix == ".svelte":
                seen.add(path)
    return sorted(seen)


def main() -> int:
    files = _iter_scan_files()
    if not files:
        print("[check-no-hardcoded] no Svelte files found in scan scope", file=sys.stderr)
        return 2
    failures: list[tuple[Path, int, str, str]] = []
    for path in files:
        if path.name in SKIP_FILES:
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            suspect = is_suspect_line(line)
            if suspect:
                failures.append((path, lineno, suspect, line.strip()))
    if failures:
        print("[check-no-hardcoded] suspect hardcoded English strings:")
        for path, lineno, text, line in failures:
            rel = path.relative_to(REPO_ROOT)
            print(f"  {rel}:{lineno}  -> {text!r}")
            print(f"    | {line}")
        print()
        print(
            "Fix: replace with t('ui.…')/$t('…') from the i18n runtime, or add "
            "`// i18n-ignore` (script) / `<!-- i18n-ignore -->` (template) "
            "to the offending line if the string is not user-visible."
        )
        return 1
    print(f"[check-no-hardcoded] clean ({len(files)} files scanned)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
