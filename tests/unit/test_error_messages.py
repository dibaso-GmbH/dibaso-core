"""Tests for error message resolution with locale fallback."""

from __future__ import annotations

from dibaso_common.error_messages import DEFAULT_LANGUAGE, list_codes, resolve_message


class TestResolveMessage:
    def test_english_default(self) -> None:
        msg = resolve_message("DB_NOT_READY")
        assert msg == "Database connection pool is not ready."

    def test_german(self) -> None:
        msg = resolve_message("DB_NOT_READY", locale="de")
        assert msg == "Datenbankverbindungspool ist nicht bereit."

    def test_locale_code_falls_back_to_language(self) -> None:
        # de-DE → looks for de-DE.json (doesn't exist) → de.json → found
        msg = resolve_message("DB_NOT_READY", locale="de-DE")
        assert "Datenbankverbindungspool" in msg

    def test_unknown_locale_falls_back_to_english(self) -> None:
        msg = resolve_message("DB_NOT_READY", locale="ja-JP")
        assert msg == "Database connection pool is not ready."

    def test_unknown_code_returns_code(self) -> None:
        msg = resolve_message("NONEXISTENT_CODE")
        assert msg == "NONEXISTENT_CODE"

    def test_placeholder_interpolation_german(self) -> None:
        msg = resolve_message("WF_DEFINITION_NOT_FOUND", locale="de", slug="onboarding")
        assert "onboarding" in msg
        assert "Workflow" in msg

    def test_default_language_is_en(self) -> None:
        assert DEFAULT_LANGUAGE == "en"


class TestListCodes:
    def test_list_codes_en(self) -> None:
        codes = list_codes("en")
        assert "DB_NOT_READY" in codes
        assert "AUTH_FORBIDDEN" in codes

    def test_list_codes_de(self) -> None:
        codes = list_codes("de")
        assert "DB_NOT_READY" in codes

    def test_de_has_same_codes_as_en(self) -> None:
        en_codes = set(list_codes("en"))
        de_codes = set(list_codes("de"))
        assert en_codes == de_codes, (
            f"Missing in de: {en_codes - de_codes}, Extra in de: {de_codes - en_codes}"
        )
