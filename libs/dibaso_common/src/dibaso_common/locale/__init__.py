"""Locale registry and configuration for dibaso-core.

A *locale code* such as ``en-US`` or ``de-DE`` specifies both the
**language** (for translated messages) and the **regional conventions**
(date formats, decimal separators, currency placement, etc.).

Usage::

    from dibaso_common.locale import get_locale_config, DEFAULT_LOCALE_CODE

    cfg = get_locale_config("de-DE")
    cfg.date_format   # "%d.%m.%Y"
    cfg.decimal_sep   # ","
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

__all__ = [
    "LocaleConfig",
    "DEFAULT_LOCALE_CODE",
    "SUPPORTED_LOCALES",
    "get_locale_config",
    "language_for_locale",
    "parse_accept_language",
]

DEFAULT_LOCALE_CODE = "en-US"

# ---------------------------------------------------------------------------
# Locale configuration dataclass
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LocaleConfig:
    """Immutable formatting rules for a single locale."""

    code: str  # e.g. "en-US"
    language: str  # e.g. "en"

    # Date / time patterns (Python strftime)
    date_format: str  # e.g. "%m/%d/%Y"
    time_format: str  # e.g. "%I:%M %p"
    datetime_format: str  # e.g. "%m/%d/%Y %I:%M %p"

    # Number formatting
    decimal_sep: str  # "." or ","
    thousands_sep: str  # "," or "."

    # Currency
    currency_code: str  # ISO 4217 default, e.g. "USD"
    currency_symbol: str  # e.g. "$"
    currency_symbol_position: str  # "prefix" | "suffix"
    currency_decimal_places: int  # typically 2


# ---------------------------------------------------------------------------
# Built-in locale definitions
# ---------------------------------------------------------------------------

_EN_US = LocaleConfig(
    code="en-US",
    language="en",
    date_format="%m/%d/%Y",
    time_format="%I:%M %p",
    datetime_format="%m/%d/%Y %I:%M %p",
    decimal_sep=".",
    thousands_sep=",",
    currency_code="USD",
    currency_symbol="$",
    currency_symbol_position="prefix",
    currency_decimal_places=2,
)

_DE_DE = LocaleConfig(
    code="de-DE",
    language="de",
    date_format="%d.%m.%Y",
    time_format="%H:%M",
    datetime_format="%d.%m.%Y %H:%M",
    decimal_sep=",",
    thousands_sep=".",
    currency_code="EUR",
    currency_symbol="€",
    currency_symbol_position="suffix",
    currency_decimal_places=2,
)

_REGISTRY: dict[str, LocaleConfig] = {
    "en-US": _EN_US,
    "de-DE": _DE_DE,
}

SUPPORTED_LOCALES: frozenset[str] = frozenset(_REGISTRY)


def register_locale(config: LocaleConfig) -> None:
    """Register a custom locale at runtime (e.g. from a plugin)."""
    _REGISTRY[config.code] = config


# ---------------------------------------------------------------------------
# Lookup helpers
# ---------------------------------------------------------------------------


def language_for_locale(locale_code: str) -> str:
    """Extract the language subtag from a locale code.

    ``"de-DE"`` → ``"de"``, ``"en"`` → ``"en"``.
    """
    return locale_code.split("-")[0].lower()


def get_locale_config(locale_code: str | None = None) -> LocaleConfig:
    """Return the :class:`LocaleConfig` for *locale_code*.

    Falls back through: exact match → language-only match → default.
    """
    if not locale_code:
        return _REGISTRY[DEFAULT_LOCALE_CODE]

    # Normalise common variants: "en_US" → "en-US", "DE-de" → "de-DE"
    normalised = locale_code.replace("_", "-")
    parts = normalised.split("-")
    if len(parts) == 2:
        normalised = f"{parts[0].lower()}-{parts[1].upper()}"
    else:
        normalised = parts[0].lower()

    # Exact match
    if normalised in _REGISTRY:
        return _REGISTRY[normalised]

    # Language-only fallback (e.g. "de" → first "de-*" in registry)
    lang = normalised.split("-")[0].lower()
    for code, cfg in _REGISTRY.items():
        if cfg.language == lang:
            return cfg

    return _REGISTRY[DEFAULT_LOCALE_CODE]


# ---------------------------------------------------------------------------
# Accept-Language parser
# ---------------------------------------------------------------------------

_LANG_RE = re.compile(
    r"([a-zA-Z]{1,8}(?:-[a-zA-Z0-9]{1,8})*)"
    r"(?:\s*;\s*q\s*=\s*([\d.]+))?"
)


def parse_accept_language(header: str | None) -> Sequence[str]:
    """Parse an ``Accept-Language`` header into a quality-sorted list of tags.

    Returns tags in descending preference order.  Unknown or malformed
    entries are silently dropped.

    >>> parse_accept_language("de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7")
    ['de-DE', 'de', 'en-US', 'en']
    """
    if not header:
        return []
    pairs: list[tuple[float, str]] = []
    for match in _LANG_RE.finditer(header):
        tag = match.group(1)
        q = float(match.group(2)) if match.group(2) else 1.0
        pairs.append((q, tag))
    pairs.sort(key=lambda p: p[0], reverse=True)
    return [tag for _, tag in pairs]
