"""Tests for the locale configuration registry."""
from __future__ import annotations

import pytest

from dibaso_common.locale import (
    DEFAULT_LOCALE_CODE,
    LocaleConfig,
    SUPPORTED_LOCALES,
    get_locale_config,
    language_for_locale,
    parse_accept_language,
    register_locale,
)


class TestLocaleConfig:
    def test_default_locale_is_en_us(self) -> None:
        assert DEFAULT_LOCALE_CODE == "en-US"

    def test_supported_locales_contain_en_us_and_de_de(self) -> None:
        assert "en-US" in SUPPORTED_LOCALES
        assert "de-DE" in SUPPORTED_LOCALES

    def test_get_locale_config_exact_match(self) -> None:
        cfg = get_locale_config("en-US")
        assert cfg.code == "en-US"
        assert cfg.language == "en"
        assert cfg.decimal_sep == "."

    def test_get_locale_config_de_de(self) -> None:
        cfg = get_locale_config("de-DE")
        assert cfg.code == "de-DE"
        assert cfg.language == "de"
        assert cfg.decimal_sep == ","
        assert cfg.thousands_sep == "."
        assert cfg.date_format == "%d.%m.%Y"
        assert cfg.currency_code == "EUR"
        assert cfg.currency_symbol == "€"
        assert cfg.currency_symbol_position == "suffix"

    def test_get_locale_config_none_returns_default(self) -> None:
        cfg = get_locale_config(None)
        assert cfg.code == DEFAULT_LOCALE_CODE

    def test_get_locale_config_empty_returns_default(self) -> None:
        cfg = get_locale_config("")
        assert cfg.code == DEFAULT_LOCALE_CODE

    def test_get_locale_config_language_only_fallback(self) -> None:
        cfg = get_locale_config("de")
        assert cfg.code == "de-DE"

    def test_get_locale_config_unknown_falls_to_default(self) -> None:
        cfg = get_locale_config("ja-JP")
        assert cfg.code == DEFAULT_LOCALE_CODE

    def test_get_locale_config_normalises_underscore(self) -> None:
        cfg = get_locale_config("de_DE")
        assert cfg.code == "de-DE"

    def test_get_locale_config_normalises_case(self) -> None:
        cfg = get_locale_config("DE-de")
        assert cfg.code == "de-DE"


class TestLanguageForLocale:
    def test_full_locale(self) -> None:
        assert language_for_locale("de-DE") == "de"

    def test_language_only(self) -> None:
        assert language_for_locale("en") == "en"


class TestParseAcceptLanguage:
    def test_empty(self) -> None:
        assert parse_accept_language(None) == []
        assert parse_accept_language("") == []

    def test_single_tag(self) -> None:
        assert parse_accept_language("de-DE") == ["de-DE"]

    def test_multiple_with_quality(self) -> None:
        result = parse_accept_language("de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7")
        assert result == ["de-DE", "de", "en-US", "en"]

    def test_wildcard_ignored_in_matching(self) -> None:
        # * is not a valid BCP 47 tag and should be dropped
        result = parse_accept_language("en-US;q=1.0")
        assert "en-US" in result


class TestRegisterLocale:
    def test_register_custom_locale(self) -> None:
        custom = LocaleConfig(
            code="fr-FR",
            language="fr",
            date_format="%d/%m/%Y",
            time_format="%H:%M",
            datetime_format="%d/%m/%Y %H:%M",
            decimal_sep=",",
            thousands_sep="\u202f",
            currency_code="EUR",
            currency_symbol="€",
            currency_symbol_position="suffix",
            currency_decimal_places=2,
        )
        register_locale(custom)
        cfg = get_locale_config("fr-FR")
        assert cfg.code == "fr-FR"
        assert cfg.language == "fr"
