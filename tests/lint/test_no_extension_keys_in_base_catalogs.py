"""Plan 160 E1 — base catalogs must not contain extension-owned keys/codes.

The framework base catalogs (``dibaso_common.ui_messages`` and
``dibaso_common.error_messages``) must never carry removable domain keys
or codes. Extension namespaces (customer., linkedin., bank_account., and the
CUSTOMER_/LINKEDIN_/BANK_ACCOUNT_ error families) belong to extension
capsules, not the base catalogs.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

_COMMON = Path(__file__).resolve().parents[2] / "libs" / "dibaso_common" / "src" / "dibaso_common"
_UI_DIR = _COMMON / "ui_messages"
_ERR_DIR = _COMMON / "error_messages"

_FORBIDDEN_UI_PREFIXES = ("customer.", "customer_notes.", "customer_linkedin.",
                          "linkedin.", "bank_account.", "entity.customer.")
_FORBIDDEN_ERROR_PREFIXES = ("CUSTOMER_", "LINKEDIN_", "BANK_ACCOUNT_")


@pytest.mark.parametrize("locale", ["en", "de"])
def test_base_ui_catalog_has_no_extension_keys(locale: str) -> None:
    catalog = json.loads((_UI_DIR / f"{locale}.json").read_text("utf-8"))
    offenders = [
        k for k in catalog if any(k.startswith(p) for p in _FORBIDDEN_UI_PREFIXES)
    ]
    assert not offenders, f"base ui_messages/{locale}.json owns extension keys: {offenders}"


@pytest.mark.parametrize("locale", ["en", "de"])
def test_base_error_catalog_has_no_extension_codes(locale: str) -> None:
    catalog = json.loads((_ERR_DIR / f"{locale}.json").read_text("utf-8"))
    offenders = [
        c for c in catalog if any(c.startswith(p) for p in _FORBIDDEN_ERROR_PREFIXES)
    ]
    assert not offenders, f"base error_messages/{locale}.json owns extension codes: {offenders}"
