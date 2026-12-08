"""Dates, numbers and currency in the conventions of a locale code, e.g. ``format_number(1234.5, "de-DE")`` -> ``1.234,5``."""

import math
from datetime import date, datetime, time
from decimal import Decimal

from . import get_locale_config

__all__ = [
    "format_date",
    "format_time",
    "format_datetime",
    "format_number",
    "format_currency",
]

Numeric = int | float | Decimal


def format_date(value: date | datetime, locale_code: str | None = None) -> str:
    return value.strftime(get_locale_config(locale_code).date_format)


def format_time(value: time | datetime, locale_code: str | None = None) -> str:
    return value.strftime(get_locale_config(locale_code).time_format)


def format_datetime(value: datetime, locale_code: str | None = None) -> str:
    return value.strftime(get_locale_config(locale_code).datetime_format)


def format_number(
    value: Numeric,
    locale_code: str | None = None,
    *,
    decimal_places: int | None = None,
) -> str:
    """Locale separators; ``decimal_places=None`` keeps the value's own precision."""
    cfg = get_locale_config(locale_code)
    if isinstance(value, Decimal):
        text = str(value if decimal_places is None else round(value, decimal_places))
    elif isinstance(value, float):
        if decimal_places is not None:
            text = f"{value:.{decimal_places}f}"
        else:
            text = f"{value:g}" if value == value and not math.isinf(value) else str(value)
    elif isinstance(value, int) and decimal_places:
        text = f"{value}.{'0' * decimal_places}"
    else:
        text = str(value)

    sign = "-" if text.startswith("-") else ""
    int_part, _, frac_part = text.removeprefix("-").partition(".")
    head = len(int_part) % 3 or 3
    grouped = cfg.thousands_sep.join(
        [int_part[:head], *(int_part[i : i + 3] for i in range(head, len(int_part), 3))]
    )
    return f"{sign}{grouped}{cfg.decimal_sep}{frac_part}" if frac_part else f"{sign}{grouped}"


def format_currency(
    value: Numeric,
    locale_code: str | None = None,
    *,
    currency_code: str | None = None,
) -> str:
    """Locale symbol for the locale's currency, the ISO code for any other *currency_code*."""
    cfg = get_locale_config(locale_code)
    formatted = format_number(value, locale_code, decimal_places=cfg.currency_decimal_places)
    symbol = cfg.currency_symbol
    if currency_code and currency_code.upper() != cfg.currency_code:
        symbol = currency_code.upper()
    if cfg.currency_symbol_position == "prefix":
        return f"{symbol}{formatted}"
    return f"{formatted} {symbol}"
