"""Guardrail: every ``AppError("CODE")`` raised and every ``AdmissionReason("CODE")``
returned in libs/ or apps/ must have a translation in both en.json and de.json catalogs.

This complements ``test_error_messages.py`` (which checks that en/de carry
the same keys) by verifying the *raised* set is a subset of the *catalog*.

Codes raised dynamically (e.g. ``AppError(code)`` with a variable) are not
caught here — they should add a comment ``# error-code-raised: X, Y`` next
to the raise so this test can pick them up.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from dibaso_common.error_messages import list_codes

REPO_ROOT = Path(__file__).resolve().parents[2]
SCAN_ROOTS = [REPO_ROOT / "libs", REPO_ROOT / "apps"]
LITERAL_RE = re.compile(r"""(?:AppError|AdmissionReason)\(\s*['"]([A-Z][A-Z0-9_]+)['"]""")


def _collect_raised_codes() -> set[str]:
    codes: set[str] = set()
    for root in SCAN_ROOTS:
        for py in root.rglob("*.py"):
            if "__pycache__" in py.parts:
                continue
            try:
                text = py.read_text(encoding="utf-8")
            except OSError:
                continue
            codes.update(LITERAL_RE.findall(text))
    return codes


def test_every_raised_error_code_has_en_translation() -> None:
    raised = _collect_raised_codes()
    en = set(list_codes("en"))
    missing = sorted(raised - en)
    assert not missing, f"Codes raised but missing from en.json: {missing}"


def test_every_raised_error_code_has_de_translation() -> None:
    raised = _collect_raised_codes()
    de = set(list_codes("de"))
    missing = sorted(raised - de)
    assert not missing, f"Codes raised but missing from de.json: {missing}"


@pytest.mark.parametrize("locale", ["en", "de"])
def test_translation_is_nonempty(locale: str) -> None:
    from dibaso_common.error_messages import resolve_message

    raised = _collect_raised_codes()
    empty = [c for c in raised if not resolve_message(c, locale=locale).strip()]
    assert not empty, f"Empty messages in {locale}: {empty}"
