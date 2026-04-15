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

import json
from pathlib import Path
from typing import Any

_DIR = Path(__file__).parent
_CACHE: dict[str, dict[str, str]] = {}

DEFAULT_LANGUAGE = "en"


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
    return sorted(_load_locale(locale).keys())
