"""Guardrail: the bundled UI label catalogs must have identical key sets.

Every key present in ``en.json`` MUST also be present in ``de.json`` and
vice versa. This prevents silent fallback (a German user seeing an English
string, or a raw key) caused by an author adding a key to one catalog and
forgetting the other.

See ``_devel/152_frontend_i18n_hardening_plan.yaml`` task P4.
"""

from __future__ import annotations

from dibaso_common.ui_messages import load_catalog


def test_en_de_ui_message_catalogs_have_identical_keys() -> None:
    en = load_catalog("en")
    de = load_catalog("de")

    assert en, "en.json UI label catalog must not be empty"
    assert de, "de.json UI label catalog must not be empty"

    en_keys = set(en)
    de_keys = set(de)

    missing_in_de = sorted(en_keys - de_keys)
    missing_in_en = sorted(de_keys - en_keys)

    assert not missing_in_de, (
        "Keys present in en.json but missing from de.json: " f"{missing_in_de}"
    )
    assert not missing_in_en, (
        "Keys present in de.json but missing from en.json: " f"{missing_in_en}"
    )


def test_ui_message_values_are_non_empty_strings() -> None:
    for locale in ("en", "de"):
        catalog = load_catalog(locale)
        for key, value in catalog.items():
            assert isinstance(value, str), (
                f"{locale}.json key {key!r} must map to a string, "
                f"got {type(value).__name__}"
            )
            assert value.strip(), f"{locale}.json key {key!r} must not be empty"
