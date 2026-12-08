"""Unit tests for the match scoring pipeline (L7)."""

from __future__ import annotations

from dibaso_examples.match_scoring import (
    AddressScore,
    MatchConfig,
    NameScore,
    _given_name_factor,
    route_match,
    score_address,
    score_name,
)

# ---------------------------------------------------------------------------
# MatchConfig tests
# ---------------------------------------------------------------------------


class TestMatchConfig:
    def test_from_dict_defaults(self):
        cfg = MatchConfig.from_dict(None)
        assert cfg.name_auto_merge == 0.98
        assert cfg.name_review == 0.65
        assert cfg.name_min == 0.35
        assert cfg.weight_name == 0.6

    def test_from_dict_custom(self):
        cfg = MatchConfig.from_dict(
            {
                "name": {
                    "auto_merge_threshold": 0.95,
                    "review_threshold": 0.70,
                    "min_similarity": 0.40,
                },
                "address": {
                    "auto_merge_threshold": 0.90,
                    "review_threshold": 0.60,
                    "min_similarity": 0.30,
                },
            }
        )
        assert cfg.name_auto_merge == 0.95
        assert cfg.address_auto_merge == 0.90

    def test_validate_good(self):
        cfg = MatchConfig.from_dict(None)
        assert cfg.validate() == []

    def test_validate_auto_merge_too_low(self):
        cfg = MatchConfig(
            name_auto_merge=0.60,
            name_review=0.50,
            name_min=0.30,
            address_auto_merge=0.95,
            address_review=0.55,
            address_min=0.25,
        )
        errors = cfg.validate()
        assert any("0.70" in e for e in errors)

    def test_validate_review_gte_auto(self):
        cfg = MatchConfig(
            name_auto_merge=0.95,
            name_review=0.95,
            name_min=0.30,
            address_auto_merge=0.95,
            address_review=0.55,
            address_min=0.25,
        )
        errors = cfg.validate()
        assert any("review_threshold" in e for e in errors)


# ---------------------------------------------------------------------------
# Given name factor tests
# ---------------------------------------------------------------------------


class TestGivenNameFactor:
    def test_full_match(self):
        tokens_a = [
            {"token": "DRAGOS", "is_initial": False},
            {"token": "OVIDIU", "is_initial": False},
        ]
        tokens_b = [
            {"token": "DRAGOS", "is_initial": False},
            {"token": "OVIDIU", "is_initial": False},
        ]
        assert _given_name_factor(tokens_a, tokens_b) == 1.0

    def test_subset_match(self):
        tokens_a = [{"token": "DRAGOS", "is_initial": False}]
        tokens_b = [
            {"token": "DRAGOS", "is_initial": False},
            {"token": "OVIDIU", "is_initial": False},
        ]
        factor = _given_name_factor(tokens_a, tokens_b)
        assert 0.5 < factor < 0.8  # subset → ~0.7

    def test_initial_match(self):
        tokens_a = [{"token": "D", "is_initial": True}]
        tokens_b = [{"token": "DRAGOS", "is_initial": False}]
        assert _given_name_factor(tokens_a, tokens_b) == 0.4

    def test_no_overlap(self):
        tokens_a = [{"token": "HANS", "is_initial": False}]
        tokens_b = [{"token": "DRAGOS", "is_initial": False}]
        factor = _given_name_factor(tokens_a, tokens_b)
        assert factor <= 0.5  # partial or no match

    def test_phonetic_match(self):
        tokens_a = [{"token": "RAINER", "is_initial": False}]
        tokens_b = [{"token": "REINER", "is_initial": False}]
        assert _given_name_factor(tokens_a, tokens_b) == 0.9

    def test_both_empty(self):
        assert _given_name_factor([], []) == 1.0

    def test_one_empty(self):
        assert _given_name_factor([], [{"token": "DRAGOS", "is_initial": False}]) == 0.0


# ---------------------------------------------------------------------------
# Address scoring tests
# ---------------------------------------------------------------------------


class TestAddressScoring:
    def test_exact_hash(self):
        result = score_address("abc123", "GENEVE", "1204", "CH", "abc123", "GENEVE", "1204", "CH")
        assert result.score == 1.0

    def test_same_city_postal(self):
        result = score_address("abc", "GENEVE", "1204", "CH", "xyz", "GENEVE", "1204", "CH")
        assert result.score == 0.8

    def test_same_city_diff_postal(self):
        result = score_address("abc", "GENEVE", "1204", "CH", "xyz", "GENEVE", "1205", "CH")
        assert result.score == 0.5

    def test_same_country_only(self):
        result = score_address("abc", "GENEVE", "1204", "CH", "xyz", "ZURICH", "8001", "CH")
        assert result.score == 0.2

    def test_no_overlap(self):
        result = score_address("abc", "GENEVE", "1204", "CH", "xyz", "BERLIN", "10115", "DE")
        assert result.score == 0.0


# ---------------------------------------------------------------------------
# Name scoring tests
# ---------------------------------------------------------------------------


class TestNameScoring:
    def test_exact_surname(self):
        result = score_name(
            input_surname_cologne="67",
            input_given_tokens=[{"token": "MAX", "is_initial": False}],
            candidate_surname_cologne="67",
            candidate_given_tokens=[{"token": "MAX", "is_initial": False}],
            input_surname_norm="MEIER",
            candidate_surname_norm="MEIER",
        )
        assert result.surname_score == 1.0
        assert result.given_name_factor == 1.0
        assert result.combined == 1.0

    def test_phonetic_match_meyer_meier(self):
        result = score_name(
            input_surname_cologne="67",
            input_given_tokens=[{"token": "HANS", "is_initial": False}],
            candidate_surname_cologne="67",
            candidate_given_tokens=[{"token": "HANS", "is_initial": False}],
            input_surname_norm="MEYER",
            candidate_surname_norm="MEIER",
        )
        assert result.surname_score == 0.85
        assert result.given_name_factor == 1.0
        assert result.combined == 0.85

    def test_subset_given_name(self):
        result = score_name(
            input_surname_cologne="2642",
            input_given_tokens=[
                {"token": "DRAGOS", "is_initial": False},
                {"token": "OVIDIU", "is_initial": False},
            ],
            candidate_surname_cologne="2642",
            candidate_given_tokens=[
                {"token": "DRAGOS", "is_initial": False},
            ],
            input_surname_norm="DINICUT",
            candidate_surname_norm="DINICUT",
        )
        assert result.surname_score == 1.0
        assert 0.5 < result.given_name_factor < 0.8

    def test_initial_given_name(self):
        result = score_name(
            input_surname_cologne="2642",
            input_given_tokens=[
                {"token": "D", "is_initial": True},
            ],
            candidate_surname_cologne="2642",
            candidate_given_tokens=[
                {"token": "DRAGOS", "is_initial": False},
            ],
            input_surname_norm="DINICUT",
            candidate_surname_norm="DINICUT",
        )
        assert result.surname_score == 1.0
        assert result.given_name_factor == 0.4


# ---------------------------------------------------------------------------
# Route match tests
# ---------------------------------------------------------------------------


class TestRouteMatch:
    def _config(self) -> MatchConfig:
        return MatchConfig.from_dict(
            {
                "name": {
                    "auto_merge_threshold": 0.95,
                    "review_threshold": 0.70,
                    "min_similarity": 0.40,
                },
                "address": {
                    "auto_merge_threshold": 0.90,
                    "review_threshold": 0.60,
                    "min_similarity": 0.30,
                },
            }
        )

    def test_auto_merge(self):
        """Same name + same address → auto-merge."""
        config = self._config()
        name = NameScore(surname_score=1.0, given_name_factor=1.0, combined=1.0)
        addr = AddressScore(score=1.0)
        result = route_match(name, addr, config)
        assert result.routing == "AUTO_MERGE"

    def test_auto_merge_phonetic_same_address(self):
        """Phonetic name match + exact address → auto-merge (special case)."""
        config = self._config()
        name = NameScore(surname_score=0.85, given_name_factor=1.0, combined=0.85)
        addr = AddressScore(score=1.0)
        result = route_match(name, addr, config)
        assert result.routing == "AUTO_MERGE"

    def test_hitl_review(self):
        """Subset name + same city → HITL."""
        config = self._config()
        name = NameScore(surname_score=0.85, given_name_factor=0.7, combined=0.595)
        addr = AddressScore(score=0.8)
        result = route_match(name, addr, config)
        assert result.routing == "HITL_REVIEW"

    def test_no_merge_low_name(self):
        """Completely different names → no merge."""
        config = self._config()
        name = NameScore(surname_score=0.2, given_name_factor=0.0, combined=0.0)
        addr = AddressScore(score=1.0)
        result = route_match(name, addr, config)
        assert result.routing == "NO_MERGE"

    def test_no_merge_low_address(self):
        """Same name + no address overlap, but name still in review band → HITL."""
        config = self._config()
        name = NameScore(surname_score=0.85, given_name_factor=1.0, combined=0.85)
        addr = AddressScore(score=0.0)
        result = route_match(name, addr, config)
        assert result.routing == "HITL_REVIEW"
