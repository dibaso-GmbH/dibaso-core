"""UI label catalog resolver.

Per-locale, key-based UI label catalog. Use for entity titles, field
labels, cascade descriptions, dialog text — anything user-visible that
is NOT an AppError message.

Loading is lazy and cached; catalogs are bundled JSON files next to
this module.

Fallback chain: requested_locale -> "en" -> raw key (with WARN log).
The lint test ``tests/lint/test_ui_messages_key_parity.py`` is the
guardrail that prevents silent fallback in practice.

See ``_devel/020_delete_cascade_plan.yaml`` decision record DR11.
"""

from __future__ import annotations


import json
import logging
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Any

__all__ = [
    "available_locales",
    "clear_registered_catalogs",
    "load_catalog",
    "registered_catalogs",
    "register_catalog",
    "resolve",
]

_LOG = logging.getLogger(__name__)
_HERE = Path(__file__).resolve().parent
_DEFAULT_LOCALE = "en"
_EXTENSION_CATALOGS: dict[str, dict[str, tuple[str, str]]] = defaultdict(dict)


@lru_cache(maxsize=8)
def load_catalog(locale: str) -> dict[str, str]:
    """Return the (cached) label catalog for ``locale`` or {} if missing."""
    path = _HERE / f"{locale}.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def available_locales() -> list[str]:
    """Return locales for which a catalog file exists in this package."""
    return sorted({p.stem for p in _HERE.glob("*.json")} | set(_EXTENSION_CATALOGS))


def _locale_chain(locale: str | None) -> list[str]:
    requested = locale or _DEFAULT_LOCALE
    chain = [requested]
    language = requested.split("-", 1)[0].lower()
    if language != requested:
        chain.append(language)
    if language != _DEFAULT_LOCALE:
        chain.append(_DEFAULT_LOCALE)
    return chain


def register_catalog(
    *,
    owner: str,
    locale: str,
    messages: dict[str, str],
) -> None:
    """Register extension-owned UI labels for one locale.

    Duplicate keys are allowed only when they resolve to the same value. A
    conflicting duplicate raises ``ValueError`` at startup so removable
    extension text cannot silently override framework text or another
    extension's text.
    """
    catalog = _EXTENSION_CATALOGS[locale]
    base = load_catalog(locale)
    for key, value in messages.items():
        existing = catalog.get(key)
        if existing is not None and existing[1] != value:
            raise ValueError(
                f"UI label key {key!r} already registered by {existing[0]!r}"
            )
        if key in base and base[key] != value:
            raise ValueError(
                f"UI label key {key!r} conflicts with framework base catalog"
            )
        catalog[key] = (owner, value)


def clear_registered_catalogs() -> None:
    """Clear extension catalogs. Intended for tests."""
    _EXTENSION_CATALOGS.clear()


def registered_catalogs() -> dict[str, dict[str, str]]:
    """Return registered extension catalogs without owner metadata."""
    return {
        locale: {key: value for key, (_, value) in catalog.items()}
        for locale, catalog in _EXTENSION_CATALOGS.items()
    }


def resolve(key: str, locale: str | None = None, **meta: Any) -> str:
    """Resolve a UI label key to a localised string.

    Lookup order: ``locale`` catalog, then ``en`` catalog, then ``key`` itself.
    A WARN is logged on each fallback so missing keys are visible in dev
    and CI.
    """
    requested = locale or _DEFAULT_LOCALE
    template = None
    matched_locale = None
    for loc in _locale_chain(requested):
        ext = _EXTENSION_CATALOGS.get(loc, {})
        if key in ext:
            template = ext[key][1]
            matched_locale = loc
            break
        template = load_catalog(loc).get(key)
        if template is not None:
            matched_locale = loc
            break
    if template is not None and matched_locale != requested:
        _LOG.warning(
            "ui_label_missing locale=%s key=%s fallback=%s",
            requested,
            key,
            matched_locale,
        )
    if template is None:
        _LOG.warning(
            "ui_label_missing locale=%s key=%s fallback=raw_key", requested, key
        )
        return key
    if not meta:
        return template
    try:
        return template.format(**meta)
    except (KeyError, IndexError):
        # Missing placeholder values should not crash UI rendering;
        # return the template unformatted and log.
        _LOG.warning("ui_label_format_failed key=%s meta_keys=%s", key, list(meta))
        return template
