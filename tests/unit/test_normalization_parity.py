"""Cross-backend parity tests for normalization and Cologne phonetic.

These tests verify the Python fallback produces the same Cologne codes
and output structure as what the Rust backend would produce.
Since the Rust backend may not be available in CI (PyO3 wheel not built
for Python 3.14), these tests run only the Python fallback and verify
its correctness against known test vectors.
"""

from __future__ import annotations

import pytest
from dibaso_examples.rust_hooks import PythonFallbackNormalizer
from dibaso_party.text import cologne_phonetic

# ---------------------------------------------------------------------------
# Cologne phonetic test vectors
# ---------------------------------------------------------------------------

COLOGNE_VECTORS = [
    ("Müller-Lüdenscheidt", "65752682"),  # full compound; "65752" is Müller alone
    ("Breschnew", "17863"),
    ("MEIER", None),  # will compare against MEYER
    ("MEYER", None),  # both should produce the same code
    ("MUELLER", None),  # compare with MULLER
    ("MULLER", None),
    ("A", "0"),
    ("", ""),
]


class TestColognePhonetic:
    def test_known_vectors(self):
        for name, expected in COLOGNE_VECTORS:
            if expected is not None:
                assert cologne_phonetic(name) == expected, f"Failed for {name}"

    def test_meyer_meier_parity(self):
        assert cologne_phonetic("MEYER") == cologne_phonetic("MEIER")

    def test_mueller_muller_parity(self):
        assert cologne_phonetic("MUELLER") == cologne_phonetic("MULLER")


# ---------------------------------------------------------------------------
# Python fallback output structure tests
# ---------------------------------------------------------------------------


class TestPythonFallbackStructure:
    @pytest.fixture
    def normalizer(self):
        return PythonFallbackNormalizer()

    def test_has_all_fields(self, normalizer):
        result = normalizer.normalize(
            country_code="CH",
            street_line="Rue du Rhône 42",
            postal_code="1204",
            city="Genève",
            first_name="Max",
            last_name="Meier",
        )
        assert hasattr(result, "country_code")
        assert hasattr(result, "postal_code")
        assert hasattr(result, "city")
        assert hasattr(result, "street_line")
        assert hasattr(result, "first_name_key")
        assert hasattr(result, "last_name_key")
        assert hasattr(result, "full_name_key")
        assert hasattr(result, "phonetic_tokens")
        assert hasattr(result, "address_hash")
        assert hasattr(result, "backend")
        # New L1/L3 fields
        assert hasattr(result, "surname_norm")
        assert hasattr(result, "given_names_norm")
        assert hasattr(result, "given_name_tokens")
        assert hasattr(result, "title")
        assert hasattr(result, "surname_cologne")

    def test_backend_label(self, normalizer):
        result = normalizer.normalize(
            country_code="CH",
            street_line="S 1",
            postal_code="1204",
            city="Geneva",
            first_name="Max",
            last_name="Meier",
        )
        assert result.backend == "python-fallback"

    def test_title_stripping(self, normalizer):
        result = normalizer.normalize(
            country_code="CH",
            street_line="S 1",
            postal_code="1204",
            city="Geneva",
            first_name="Dr. Dragos-Ovidiu",
            last_name="Dinicut",
        )
        assert result.title == "DR"
        assert "DRAGOS" in result.given_names_norm
        assert "OVIDIU" in result.given_names_norm
        assert result.surname_norm == "DINICUT"

    def test_given_name_tokens(self, normalizer):
        result = normalizer.normalize(
            country_code="CH",
            street_line="S 1",
            postal_code="1204",
            city="Geneva",
            first_name="Dragos-Ovidiu",
            last_name="Dinicut",
        )
        assert len(result.given_name_tokens) == 2
        assert result.given_name_tokens[0].token == "DRAGOS"
        assert result.given_name_tokens[1].token == "OVIDIU"
        assert not result.given_name_tokens[0].is_initial

    def test_initial_detection(self, normalizer):
        result = normalizer.normalize(
            country_code="DE",
            street_line="S 1",
            postal_code="10115",
            city="Berlin",
            first_name="H.",
            last_name="Muster",
        )
        assert len(result.given_name_tokens) == 1
        assert result.given_name_tokens[0].token == "H"
        assert result.given_name_tokens[0].is_initial

    def test_no_hardcoded_folding(self, normalizer):
        # MEYER should stay MEYER in last_name_key (no more → MEIER)
        result = normalizer.normalize(
            country_code="CH",
            street_line="S 1",
            postal_code="8001",
            city="Zürich",
            first_name="Hans",
            last_name="Meyer",
        )
        assert result.last_name_key == "MEYER"

    def test_surname_cologne_present(self, normalizer):
        result = normalizer.normalize(
            country_code="CH",
            street_line="S 1",
            postal_code="1204",
            city="Geneva",
            first_name="Max",
            last_name="Meier",
        )
        assert result.surname_cologne != ""
