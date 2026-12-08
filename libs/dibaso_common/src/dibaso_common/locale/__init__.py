"""Locale registry: a code such as ``de-DE`` selects the message language and the regional formats."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

__all__ = [
    "LocaleConfig",
    "DEFAULT_LOCALE_CODE",
    "SUPPORTED_LOCALES",
    "get_locale_config",
    "language_for_locale",
    "parse_accept_language",
    "request_locale",
]

DEFAULT_LOCALE_CODE = "en-US"


@dataclass(frozen=True, slots=True)
class LocaleConfig:
    code: str
    language: str
    date_format: str
    time_format: str
    datetime_format: str
    decimal_sep: str
    thousands_sep: str
    currency_code: str
    currency_symbol: str
    currency_symbol_position: str
    currency_decimal_places: int


_REGISTRY = {
    "en-US": LocaleConfig(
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
    ),
    "de-DE": LocaleConfig(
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
    ),
}

SUPPORTED_LOCALES: frozenset[str] = frozenset(_REGISTRY)

_LANG_RE = re.compile(r"([a-zA-Z]{1,8}(?:-[a-zA-Z0-9]{1,8})*)(?:\s*;\s*q\s*=\s*([\d.]+))?")


def language_for_locale(locale_code: str) -> str:
    return locale_code.split("-")[0].lower()


def get_locale_config(locale_code: str | None = None) -> LocaleConfig:
    """Exact match after normalising ``en_us``/``DE-de``, then the first locale of the language, then the default."""
    if not locale_code:
        return _REGISTRY[DEFAULT_LOCALE_CODE]
    parts = locale_code.replace("_", "-").split("-")
    normalised = f"{parts[0].lower()}-{parts[1].upper()}" if len(parts) == 2 else parts[0].lower()
    if normalised in _REGISTRY:
        return _REGISTRY[normalised]
    language = language_for_locale(normalised)
    return next(
        (cfg for cfg in _REGISTRY.values() if cfg.language == language),
        _REGISTRY[DEFAULT_LOCALE_CODE],
    )


def parse_accept_language(header: str | None) -> Sequence[str]:
    """Tags of an ``Accept-Language`` header, highest quality first."""
    pairs = [
        (float(match.group(2)) if match.group(2) else 1.0, match.group(1))
        for match in _LANG_RE.finditer(header or "")
    ]
    pairs.sort(key=lambda pair: pair[0], reverse=True)
    return [tag for _, tag in pairs]


def request_locale(headers: Mapping[str, str]) -> str:
    """``X-Locale``, else the first ``Accept-Language`` tag the registry serves, else the default."""
    explicit = headers.get("x-locale")
    if explicit:
        return get_locale_config(explicit).code
    for tag in parse_accept_language(headers.get("accept-language")):
        cfg = get_locale_config(tag)
        if cfg.code != DEFAULT_LOCALE_CODE or language_for_locale(tag) == cfg.language:
            return cfg.code
    return DEFAULT_LOCALE_CODE
