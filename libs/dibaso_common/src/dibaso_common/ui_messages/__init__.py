"""UI label catalog (entity titles, field labels, dialog text: everything user-visible that is not an AppError).

Lookups walk ``de-DE`` -> ``de`` -> ``en`` -> the raw key, logging a warning on every fallback;
``tests/lint/test_ui_messages_key_parity.py`` keeps the bundled catalogs in parity.
"""

import logging
from pathlib import Path
from typing import Any

from ..ownership import assert_extension_ui_key
from ..ownership.catalog import DEFAULT_LANGUAGE, OwnedCatalog, locale_chain

__all__ = [
    "available_locales",
    "clear_owner",
    "clear_registered_catalogs",
    "load_catalog",
    "merged_catalog",
    "owner_of",
    "ownership_map",
    "registered_catalogs",
    "register_catalog",
    "resolve",
]

_LOG = logging.getLogger(__name__)
_HERE = Path(__file__).resolve().parent
_CATALOG = OwnedCatalog(_HERE, "UI label key", assert_extension_ui_key)


def load_catalog(locale: str) -> dict[str, str]:
    return _CATALOG.base(locale)


def available_locales() -> list[str]:
    return sorted({p.stem for p in _HERE.glob("*.json")} | set(_CATALOG.extensions))


def register_catalog(*, owner: str, locale: str, messages: dict[str, str]) -> None:
    """Register extension-owned labels; a key may only be re-registered with the same text."""
    _CATALOG.register(owner, locale, messages)


def clear_registered_catalogs() -> None:
    _CATALOG.extensions.clear()


def clear_owner(owner: str) -> None:
    """Drop every label of *owner*, e.g. on extension deactivation (plan 160 E6)."""
    _CATALOG.clear_owner(owner)


def owner_of(key: str, locale: str | None = None) -> str:
    return _CATALOG.owner_of(key, locale or DEFAULT_LANGUAGE)


def ownership_map(locale: str) -> dict[str, str]:
    return {key: owner_of(key, locale) for key in merged_catalog(locale)}


def registered_catalogs() -> dict[str, dict[str, str]]:
    return _CATALOG.registered()


def merged_catalog(locale: str) -> dict[str, str]:
    """The bundle for ``GET /v1/ui/labels/{locale}``: the most specific locale wins, extensions over base."""
    merged: dict[str, str] = {}
    for loc in reversed(locale_chain(locale)):
        merged.update(_CATALOG.base(loc))
        merged.update({k: v for k, (_, v) in _CATALOG.extensions.get(loc, {}).items()})
    return merged


def resolve(key: str, locale: str | None = None, **meta: Any) -> str:
    requested = locale or DEFAULT_LANGUAGE
    found = _CATALOG.lookup(key, requested)
    if found is None:
        _LOG.warning("ui_label_missing locale=%s key=%s fallback=raw_key", requested, key)
        return key
    template, matched_locale = found
    if matched_locale != requested:
        _LOG.warning(
            "ui_label_missing locale=%s key=%s fallback=%s", requested, key, matched_locale
        )
    if not meta:
        return template
    try:
        return template.format(**meta)
    except KeyError, IndexError:
        _LOG.warning("ui_label_format_failed key=%s meta_keys=%s", key, list(meta))
        return template
