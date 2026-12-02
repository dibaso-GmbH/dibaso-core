"""Locale-aware formatting utilities.

All formatters accept a ``locale_code`` (e.g. ``"de-DE"``) and format the
value according to the regional conventions registered for that locale.

Usage::

    from dibaso_common.locale.formatters import format_date, format_number

    format_date(date.today(), "de-DE")   # "28.06.2025"
    format_number(1234.5, "de-DE")       # "1.234,5"
"""

from __future__ import annotations

import math
from datetime import date, datetime, time
from decimal import Decimal
from typing import Union

from . import get_locale_config

__all__ = [
    "format_date",
    "format_time",
    "format_datetime",
    "format_number",
    "format_currency",
]

Numeric = Union[int, float, Decimal]


# ---------------------------------------------------------------------------
# Date / time
# ---------------------------------------------------------------------------


def format_date(value: date | datetime, locale_code: str | None = None) -> str:
    """Format a date according to the locale's date pattern."""
    cfg = get_locale_config(locale_code)
    return value.strftime(cfg.date_format)


def format_time(value: time | datetime, locale_code: str | None = None) -> str:
    """Format a time according to the locale's time pattern."""
    cfg = get_locale_config(locale_code)
    return value.strftime(cfg.time_format)


def format_datetime(value: datetime, locale_code: str | None = None) -> str:
    """Format a datetime according to the locale's combined pattern."""
    cfg = get_locale_config(locale_code)
    return value.strftime(cfg.datetime_format)


# ---------------------------------------------------------------------------
# Numbers
# ---------------------------------------------------------------------------


def _split_integer_groups(digits: str, sep: str) -> str:
    """Insert *sep* every 3 digits from the right."""
    if len(digits) <= 3:
        return digits
    parts: list[str] = []
    while len(digits) > 3:
        parts.append(digits[-3:])
        digits = digits[:-3]
    parts.append(digits)
    parts.reverse()
    return sep.join(parts)


def format_number(
    value: Numeric,
    locale_code: str | None = None,
    *,
    decimal_places: int | None = None,
) -> str:
    """Format a number with locale-specific separators.

    If *decimal_places* is ``None`` the original precision is preserved.
    """
    cfg = get_locale_config(locale_code)

    if isinstance(value, Decimal):
        if decimal_places is not None:
            value = round(value, decimal_places)
        text = str(value)
    elif isinstance(value, float):
        if decimal_places is not None:
            text = f"{value:.{decimal_places}f}"
        else:
            text = f"{value:g}" if value == value and not math.isinf(value) else str(value)
    elif isinstance(value, int) and decimal_places is not None:
        text = f"{value}.{'0' * decimal_places}" if decimal_places > 0 else str(value)
    else:
        text = str(value)

    negative = text.startswith("-")
    if negative:
        text = text[1:]

    if "." in text:
        int_part, frac_part = text.split(".", 1)
    else:
        int_part, frac_part = text, ""

    int_part = _split_integer_groups(int_part, cfg.thousands_sep)

    if frac_part:
        result = f"{int_part}{cfg.decimal_sep}{frac_part}"
    else:
        result = int_part

    return f"-{result}" if negative else result


# ---------------------------------------------------------------------------
# Currency
# ---------------------------------------------------------------------------


def format_currency(
    value: Numeric,
    locale_code: str | None = None,
    *,
    currency_code: str | None = None,
) -> str:
    """Format a monetary amount according to locale conventions.

    Uses the locale's default currency unless *currency_code* is given.
    """
    cfg = get_locale_config(locale_code)
    places = cfg.currency_decimal_places
    formatted = format_number(value, locale_code, decimal_places=places)
    symbol = cfg.currency_symbol

    if currency_code and currency_code.upper() != cfg.currency_code:
        # Foreign currency — use the ISO code instead of the symbol
        symbol = currency_code.upper()

    if cfg.currency_symbol_position == "prefix":
        return f"{symbol}{formatted}"
    return f"{formatted}\u00a0{symbol}"  # non-breaking space before suffix symbol
