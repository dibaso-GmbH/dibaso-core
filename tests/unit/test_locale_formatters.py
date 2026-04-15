"""Tests for locale-aware formatters."""
from __future__ import annotations

from datetime import date, datetime, time
from decimal import Decimal

import pytest

from dibaso_common.locale.formatters import (
    format_currency,
    format_date,
    format_datetime,
    format_number,
    format_time,
)


class TestFormatDate:
    def test_en_us(self) -> None:
        d = date(2025, 6, 28)
        assert format_date(d, "en-US") == "06/28/2025"

    def test_de_de(self) -> None:
        d = date(2025, 6, 28)
        assert format_date(d, "de-DE") == "28.06.2025"

    def test_datetime_input(self) -> None:
        dt = datetime(2025, 1, 5, 14, 30)
        assert format_date(dt, "de-DE") == "05.01.2025"


class TestFormatTime:
    def test_en_us_12h(self) -> None:
        t = time(14, 30)
        result = format_time(t, "en-US")
        assert result == "02:30 PM"

    def test_de_de_24h(self) -> None:
        t = time(14, 30)
        assert format_time(t, "de-DE") == "14:30"


class TestFormatDatetime:
    def test_en_us(self) -> None:
        dt = datetime(2025, 6, 28, 14, 30)
        assert format_datetime(dt, "en-US") == "06/28/2025 02:30 PM"

    def test_de_de(self) -> None:
        dt = datetime(2025, 6, 28, 14, 30)
        assert format_datetime(dt, "de-DE") == "28.06.2025 14:30"


class TestFormatNumber:
    def test_integer_en_us(self) -> None:
        assert format_number(1234567, "en-US") == "1,234,567"

    def test_integer_de_de(self) -> None:
        assert format_number(1234567, "de-DE") == "1.234.567"

    def test_float_en_us(self) -> None:
        assert format_number(1234.56, "en-US", decimal_places=2) == "1,234.56"

    def test_float_de_de(self) -> None:
        assert format_number(1234.56, "de-DE", decimal_places=2) == "1.234,56"

    def test_decimal_en_us(self) -> None:
        assert format_number(Decimal("9999.99"), "en-US") == "9,999.99"

    def test_decimal_de_de(self) -> None:
        assert format_number(Decimal("9999.99"), "de-DE") == "9.999,99"

    def test_small_number_no_thousands(self) -> None:
        assert format_number(42, "en-US") == "42"
        assert format_number(42, "de-DE") == "42"

    def test_negative(self) -> None:
        assert format_number(-1234.5, "en-US", decimal_places=1) == "-1,234.5"
        assert format_number(-1234.5, "de-DE", decimal_places=1) == "-1.234,5"

    def test_zero_decimal_places(self) -> None:
        assert format_number(1234.567, "en-US", decimal_places=0) == "1,235"

    def test_default_locale(self) -> None:
        # No locale → en-US default
        assert format_number(1000) == "1,000"


class TestFormatCurrency:
    def test_usd_en_us_prefix(self) -> None:
        assert format_currency(1234.5, "en-US") == "$1,234.50"

    def test_eur_de_de_suffix(self) -> None:
        result = format_currency(1234.5, "de-DE")
        assert result == "1.234,50\u00a0€"  # non-breaking space before €

    def test_foreign_currency_uses_iso_code(self) -> None:
        result = format_currency(100, "en-US", currency_code="EUR")
        assert result == "EUR100.00"

    def test_negative_currency(self) -> None:
        assert format_currency(-50.0, "en-US") == "$-50.00"
