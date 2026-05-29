"""Error message resolution from locale-specific translation files.

Each locale is a JSON file in this directory (e.g. ``en.json``, ``de.json``).
Message templates use Python ``str.format_map`` placeholders such as
``{detail}``.

The resolver supports full locale codes (e.g. ``de-DE``) with a fallback
chain: ``de-DE`` → ``de`` → ``en``.

Usage::

    from dibaso_common.error_messages import resolve_message

    msg = resolve_message("DB_NOT_READY")
    msg = resolve_message("WF_DEFINITION_NOT_FOUND", locale="de-DE", slug="my-workflow")
"""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
from typing import Any

_DIR = Path(__file__).parent
_CACHE: dict[str, dict[str, str]] = {}
_EXTENSION_MESSAGES: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)

DEFAULT_LANGUAGE = "en"

__all__ = [
    "DEFAULT_LANGUAGE",
    "clear_owner",
    "clear_registered_messages",
    "list_codes",
    "owner_of",
    "registered_messages",
    "register_messages",
    "resolve_message",
]


def _load_locale(locale: str) -> dict[str, str]:
    if locale in _CACHE:
        return _CACHE[locale]
    path = _DIR / f"{locale}.json"
    if not path.exists():
        _CACHE[locale] = {}
        return _CACHE[locale]
    with open(path, encoding="utf-8") as fh:
        data: dict[str, str] = json.load(fh)
    _CACHE[locale] = data
    return data


def _fallback_chain(locale: str) -> list[str]:
    """Build the locale fallback chain.

    ``"de-DE"`` → ``["de-DE", "de", "en"]``
    ``"en"``    → ``["en"]``
    """
    chain: list[str] = [locale]
    lang = locale.split("-")[0].lower()
    if lang != locale:
        chain.append(lang)
    if lang != DEFAULT_LANGUAGE:
        chain.append(DEFAULT_LANGUAGE)
    return chain


def register_messages(
    *,
    owner: str,
    locale: str,
    messages: dict[str, str],
) -> None:
    """Register extension-owned AppError message templates.

    Duplicate codes are allowed only if they carry the exact same template.
    Conflicting duplicates fail fast at startup, mirroring the UI label
    ownership rules from plan 030.
    """
    from dibaso_common.ownership import assert_extension_error_code

    catalog = _EXTENSION_MESSAGES[locale]
    base = _load_locale(locale)
    for code, template in messages.items():
        assert_extension_error_code(code, owner=owner)
        existing = catalog.get(code)
        if existing is not None and existing[1] != template:
            raise ValueError(
                f"Error code {code!r} already registered by {existing[0]!r}"
            )
        if code in base and base[code] != template:
            raise ValueError(
                f"Error code {code!r} conflicts with framework base catalog"
            )
        catalog[code] = (owner, template)


def clear_registered_messages() -> None:
    """Clear extension-owned message catalogs. Intended for tests."""
    _EXTENSION_MESSAGES.clear()


def clear_owner(owner: str) -> None:
    """Remove all error codes registered by *owner* across every locale (E6)."""
    for catalog in _EXTENSION_MESSAGES.values():
        for code in [c for c, (own, _) in catalog.items() if own == owner]:
            del catalog[code]


def owner_of(code: str, locale: str = DEFAULT_LANGUAGE) -> str:
    """Return the owner of *code* ('framework' for base-catalog codes)."""
    ext = _EXTENSION_MESSAGES.get(locale, {})
    if code in ext:
        return ext[code][0]
    ext_en = _EXTENSION_MESSAGES.get(DEFAULT_LANGUAGE, {})
    if code in ext_en:
        return ext_en[code][0]
    if code in _load_locale(DEFAULT_LANGUAGE) or code in _load_locale(locale):
        return "framework"
    return "unknown"


def registered_messages() -> dict[str, dict[str, str]]:
    """Return extension-owned messages without owner metadata."""
    return {
        locale: {code: template for code, (_, template) in catalog.items()}
        for locale, catalog in _EXTENSION_MESSAGES.items()
    }


def resolve_message(code: str, locale: str = DEFAULT_LANGUAGE, **kwargs: Any) -> str:
    """Look up the human-readable message for *code*.

    *locale* can be a full locale code like ``"de-DE"`` or a language
    code like ``"de"``.  The resolver walks the fallback chain until it
    finds a translation, falling back to English.

    Keyword arguments are interpolated into the template via
    ``str.format_map``.  If the code is not found the code itself is
    returned as the message (safe fallback).
    """
    for loc in _fallback_chain(locale):
        ext = _EXTENSION_MESSAGES.get(loc, {})
        registered = ext.get(code)
        if registered is not None:
            template = registered[1]
            if kwargs:
                try:
                    return template.format_map(kwargs)
                except (KeyError, IndexError):
                    return template
            return template
        messages = _load_locale(loc)
        template = messages.get(code)
        if template is not None:
            if kwargs:
                try:
                    return template.format_map(kwargs)
                except (KeyError, IndexError):
                    return template
            return template
    return code


def list_codes(locale: str = DEFAULT_LANGUAGE) -> list[str]:
    """Return all registered error codes for the given locale."""
    return sorted(set(_load_locale(locale).keys()) | set(_EXTENSION_MESSAGES.get(locale, {})))
