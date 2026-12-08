"""Match scoring pipeline — five-tier duplicate detection.

Tiers:
1. Exact normalized match           → score = 1.0
2. Phonetic shortlist (Cologne / DM) → candidate blocking
3. Fuzzy similarity (trigram / Levenshtein)
4. Contextual enrichment (address, org, identifiers)
5. Threshold routing (auto-merge / HITL / no-merge)

The pipeline reads extension-scoped thresholds from match_config.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from .rust_hooks import _cologne_phonetic

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Match config — extension-scoped thresholds
# ---------------------------------------------------------------------------

FRAMEWORK_DEFAULTS: dict[str, dict[str, float]] = {
    "name": {
        "auto_merge_threshold": 0.98,
        "review_threshold": 0.65,
        "min_similarity": 0.35,
    },
    "address": {
        "auto_merge_threshold": 0.95,
        "review_threshold": 0.55,
        "min_similarity": 0.25,
    },
    "weights": {
        "name": 0.6,
        "address": 0.4,
    },
}


@dataclass(frozen=True, slots=True)
class MatchConfig:
    name_auto_merge: float
    name_review: float
    name_min: float
    address_auto_merge: float
    address_review: float
    address_min: float
    weight_name: float = 0.6
    weight_address: float = 0.4

    @classmethod
    def from_dict(cls, raw: dict[str, Any] | None) -> MatchConfig:
        """Build from extension manifest match_config dict, falling back to framework defaults."""
        if not raw:
            raw = {}
        name = raw.get("name", {})
        addr = raw.get("address", {})
        weights = raw.get("weights", {})
        return cls(
            name_auto_merge=float(
                name.get("auto_merge_threshold", FRAMEWORK_DEFAULTS["name"]["auto_merge_threshold"])
            ),
            name_review=float(
                name.get("review_threshold", FRAMEWORK_DEFAULTS["name"]["review_threshold"])
            ),
            name_min=float(
                name.get("min_similarity", FRAMEWORK_DEFAULTS["name"]["min_similarity"])
            ),
            address_auto_merge=float(
                addr.get(
                    "auto_merge_threshold", FRAMEWORK_DEFAULTS["address"]["auto_merge_threshold"]
                )
            ),
            address_review=float(
                addr.get("review_threshold", FRAMEWORK_DEFAULTS["address"]["review_threshold"])
            ),
            address_min=float(
                addr.get("min_similarity", FRAMEWORK_DEFAULTS["address"]["min_similarity"])
            ),
            weight_name=float(weights.get("name", FRAMEWORK_DEFAULTS["weights"]["name"])),
            weight_address=float(weights.get("address", FRAMEWORK_DEFAULTS["weights"]["address"])),
        )

    def validate(self) -> list[str]:
        """Return list of validation errors (empty = valid)."""
        errors: list[str] = []
        if self.name_auto_merge < 0.70:
            errors.append(f"name.auto_merge_threshold ({self.name_auto_merge}) must be >= 0.70")
        if self.name_review >= self.name_auto_merge:
            errors.append("name.review_threshold must be < name.auto_merge_threshold")
        if self.name_min >= self.name_review:
            errors.append("name.min_similarity must be < name.review_threshold")
        if self.address_auto_merge < 0.70:
            errors.append(
                f"address.auto_merge_threshold ({self.address_auto_merge}) must be >= 0.70"
            )
        if self.address_review >= self.address_auto_merge:
            errors.append("address.review_threshold must be < address.auto_merge_threshold")
        if self.address_min >= self.address_review:
            errors.append("address.min_similarity must be < address.review_threshold")
        for val in (
            self.name_auto_merge,
            self.name_review,
            self.name_min,
            self.address_auto_merge,
            self.address_review,
            self.address_min,
        ):
            if not (0.0 <= val <= 1.0):
                errors.append(f"threshold {val} must be in [0.0, 1.0]")
        if self.name_auto_merge < 0.85:
            logger.warning(
                "name.auto_merge_threshold (%.2f) is below 0.85 — risk of false merges",
                self.name_auto_merge,
            )
        return errors


# ---------------------------------------------------------------------------
# Scoring data structures
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class NameScore:
    surname_score: float  # 0.0–1.0
    given_name_factor: float  # 0.0–1.0 multiplier
    combined: float  # surname_score × given_name_factor

    @property
    def score(self) -> float:
        return self.combined


@dataclass(frozen=True, slots=True)
class AddressScore:
    score: float  # 0.0–1.0


@dataclass(frozen=True, slots=True)
class MatchResult:
    name_score: NameScore
    address_score: AddressScore
    combined_score: float
    routing: str  # "AUTO_MERGE" | "HITL_REVIEW" | "NO_MERGE"


# ---------------------------------------------------------------------------
# Given name token-level scoring (L7-T4)
# ---------------------------------------------------------------------------


def _given_name_factor(
    input_tokens: list[dict[str, Any]],
    candidate_tokens: list[dict[str, Any]],
) -> float:
    """Score how well input given name tokens match candidate tokens.

    Returns a factor in [0.0, 1.0] that multiplies the surname score.
    """
    if not input_tokens and not candidate_tokens:
        return 1.0  # Both empty — match
    if not input_tokens or not candidate_tokens:
        return 0.0  # One is empty

    input_set = {t["token"] for t in input_tokens if not t.get("is_initial")}
    input_initials = {t["token"] for t in input_tokens if t.get("is_initial")}
    cand_set = {t["token"] for t in candidate_tokens if not t.get("is_initial")}
    cand_initials = {t["token"] for t in candidate_tokens if t.get("is_initial")}

    # Full match: same tokens, same count
    if input_set == cand_set and len(input_tokens) == len(candidate_tokens):
        return 1.0

    # Subset match: all of input tokens are in candidate (or vice versa)
    if input_set and cand_set and (input_set <= cand_set or cand_set <= input_set):
        # Token count ratio penalizes large gaps
        ratio = min(len(input_set), len(cand_set)) / max(len(input_set), len(cand_set))
        return 0.7 * ratio + 0.3 * 0.7  # blend toward 0.7

    if [_cologne_phonetic(t["token"]) for t in input_tokens] == [
        _cologne_phonetic(t["token"]) for t in candidate_tokens
    ]:
        return 0.9

    # Partial match: first given name matches
    if input_tokens and candidate_tokens:
        in_first = input_tokens[0]["token"]
        cand_first = candidate_tokens[0]["token"]
        if in_first == cand_first:
            return 0.5

    # Initial match: initial "D" matches token starting with "D"
    for init in input_initials:
        for ct in cand_set:
            if ct.startswith(init):
                return 0.4
    for init in cand_initials:
        for it in input_set:
            if it.startswith(init):
                return 0.4

    return 0.0


# ---------------------------------------------------------------------------
# Address scoring (L7-T5)
# ---------------------------------------------------------------------------


def score_address(
    input_address_hash: str,
    input_city: str,
    input_postal: str,
    input_country: str,
    candidate_address_hash: str,
    candidate_city: str,
    candidate_postal: str,
    candidate_country: str,
) -> AddressScore:
    """Score how well two addresses match."""
    if input_address_hash == candidate_address_hash:
        return AddressScore(score=1.0)
    if input_city == candidate_city and input_postal == candidate_postal:
        return AddressScore(score=0.8)
    if input_city == candidate_city:
        return AddressScore(score=0.5)
    if input_country == candidate_country:
        return AddressScore(score=0.2)
    return AddressScore(score=0.0)


# ---------------------------------------------------------------------------
# Name scoring — combines surname phonetic + given name tokens
# ---------------------------------------------------------------------------


def score_name(
    input_surname_cologne: str,
    input_given_tokens: list[dict[str, Any]],
    candidate_surname_cologne: str,
    candidate_given_tokens: list[dict[str, Any]],
    input_surname_norm: str,
    candidate_surname_norm: str,
    *,
    trigram_score: float | None = None,
) -> NameScore:
    """Score name similarity using phonetic codes and token analysis.

    trigram_score: if provided, the pg_trgm similarity result (external query).
    """
    # Surname scoring
    if input_surname_norm == candidate_surname_norm:
        surname_score = 1.0
    elif input_surname_cologne and input_surname_cologne == candidate_surname_cologne:
        # Same Cologne code → phonetic match
        surname_score = 0.85
    elif trigram_score is not None:
        surname_score = trigram_score
    else:
        # Use Rust-accelerated Jaro-Winkler as a fast fallback when the caller
        # didn't supply a pg_trgm similarity from Postgres.
        if input_surname_norm and candidate_surname_norm:
            from dibaso_common.matching import jaro_winkler as _jw

            surname_score = _jw(input_surname_norm, candidate_surname_norm)
        else:
            surname_score = 0.0

    given_factor = _given_name_factor(input_given_tokens, candidate_given_tokens)
    combined = surname_score * given_factor

    return NameScore(
        surname_score=surname_score,
        given_name_factor=given_factor,
        combined=combined,
    )


# ---------------------------------------------------------------------------
# Threshold routing (L7-T5, Tier 5)
# ---------------------------------------------------------------------------


def route_match(
    name_score: NameScore,
    address_score: AddressScore,
    config: MatchConfig,
) -> MatchResult:
    """Combine name + address scores, apply thresholds, route decision."""
    combined = config.weight_name * name_score.score + config.weight_address * address_score.score

    # Special case: exact address match + strong phonetic name match → auto-merge
    # even if the weighted combined doesn't reach the threshold individually.
    # Rationale: same person at the same address with phonetically identical surname
    # and matching given names is almost certainly the same person.
    if (
        address_score.score >= 1.0
        and name_score.surname_score >= 0.85
        and name_score.given_name_factor >= 0.7
    ):
        return MatchResult(
            name_score=name_score,
            address_score=address_score,
            combined_score=combined,
            routing="AUTO_MERGE",
        )

    # Apply per-dimension thresholds
    if name_score.score < config.name_min:
        routing = "NO_MERGE"
    elif address_score.score < config.address_min:
        # Name matches but address is too far
        routing = "HITL_REVIEW" if name_score.score >= config.name_review else "NO_MERGE"
    elif combined >= min(config.name_auto_merge, config.address_auto_merge):
        routing = "AUTO_MERGE"
    elif combined >= min(config.name_review, config.address_review):
        routing = "HITL_REVIEW"
    else:
        routing = "NO_MERGE"

    return MatchResult(
        name_score=name_score,
        address_score=address_score,
        combined_score=combined,
        routing=routing,
    )
