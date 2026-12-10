"""Duplicate scoring: persons by phonetic surname, given names and address; organizations by VAT ID, name key and address."""

import logging
from dataclasses import dataclass
from typing import Any

from dibaso_common.matching import jaro_winkler

from .text import canonical_token, cologne_phonetic

logger = logging.getLogger(__name__)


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
        """Build from an extension manifest match_config, falling back to framework defaults."""
        raw = raw or {}
        name = raw.get("name", {})
        addr = raw.get("address", {})
        weights = raw.get("weights", {})
        return cls(
            name_auto_merge=float(name.get("auto_merge_threshold", 0.98)),
            name_review=float(name.get("review_threshold", 0.65)),
            name_min=float(name.get("min_similarity", 0.35)),
            address_auto_merge=float(addr.get("auto_merge_threshold", 0.95)),
            address_review=float(addr.get("review_threshold", 0.55)),
            address_min=float(addr.get("min_similarity", 0.25)),
            weight_name=float(weights.get("name", 0.6)),
            weight_address=float(weights.get("address", 0.4)),
        )

    def validate(self) -> list[str]:
        """Return validation errors; empty means valid."""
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
        errors.extend(
            f"threshold {val} must be in [0.0, 1.0]"
            for val in (
                self.name_auto_merge,
                self.name_review,
                self.name_min,
                self.address_auto_merge,
                self.address_review,
                self.address_min,
            )
            if not 0.0 <= val <= 1.0
        )
        if self.name_auto_merge < 0.85:
            logger.warning(
                "name.auto_merge_threshold (%.2f) is below 0.85 — risk of false merges",
                self.name_auto_merge,
            )
        return errors


@dataclass(frozen=True, slots=True)
class NameScore:
    surname_score: float
    given_name_factor: float
    combined: float

    @property
    def score(self) -> float:
        return self.combined


@dataclass(frozen=True, slots=True)
class AddressScore:
    score: float


@dataclass(frozen=True, slots=True)
class MatchResult:
    name_score: NameScore
    address_score: AddressScore
    combined_score: float
    routing: str


def _given_name_factor(
    input_tokens: list[dict[str, Any]],
    candidate_tokens: list[dict[str, Any]],
) -> float:
    if not input_tokens and not candidate_tokens:
        return 1.0
    if not input_tokens or not candidate_tokens:
        return 0.0

    input_set = {t["token"] for t in input_tokens if not t.get("is_initial")}
    input_initials = {t["token"] for t in input_tokens if t.get("is_initial")}
    cand_set = {t["token"] for t in candidate_tokens if not t.get("is_initial")}
    cand_initials = {t["token"] for t in candidate_tokens if t.get("is_initial")}

    if input_set == cand_set and len(input_tokens) == len(candidate_tokens):
        return 1.0
    if input_set and cand_set and (input_set <= cand_set or cand_set <= input_set):
        ratio = min(len(input_set), len(cand_set)) / max(len(input_set), len(cand_set))
        return 0.7 * ratio + 0.3 * 0.7
    if [cologne_phonetic(t["token"]) for t in input_tokens] == [
        cologne_phonetic(t["token"]) for t in candidate_tokens
    ]:
        return 0.9
    if input_tokens[0]["token"] == candidate_tokens[0]["token"]:
        return 0.5
    if any(c.startswith(i) for i in input_initials for c in cand_set) or any(
        t.startswith(i) for i in cand_initials for t in input_set
    ):
        return 0.4
    return 0.0


def score_address(
    same_address: bool,
    input_city: str,
    input_postal: str,
    input_country: str,
    candidate_city: str,
    candidate_postal: str,
    candidate_country: str,
) -> AddressScore:
    """Score how well two addresses match; *same_address* means both are one location."""
    if same_address:
        return AddressScore(score=1.0)
    if input_city == candidate_city and input_postal == candidate_postal:
        return AddressScore(score=0.8)
    if input_city == candidate_city:
        return AddressScore(score=0.5)
    if input_country == candidate_country:
        return AddressScore(score=0.2)
    return AddressScore(score=0.0)


def score_name(
    input_surname_cologne: str,
    input_given_tokens: list[dict[str, Any]],
    candidate_surname_cologne: str,
    candidate_given_tokens: list[dict[str, Any]],
    input_surname_norm: str,
    candidate_surname_norm: str,
) -> NameScore:
    """Surname score (exact, Cologne code, else Jaro-Winkler) times the given-name factor."""
    if input_surname_norm == candidate_surname_norm:
        surname_score = 1.0
    elif input_surname_cologne and input_surname_cologne == candidate_surname_cologne:
        surname_score = 0.85
    elif input_surname_norm and candidate_surname_norm:
        surname_score = jaro_winkler(input_surname_norm, candidate_surname_norm)
    else:
        surname_score = 0.0
    given_factor = _given_name_factor(input_given_tokens, candidate_given_tokens)
    return NameScore(
        surname_score=surname_score,
        given_name_factor=given_factor,
        combined=surname_score * given_factor,
    )


def route_match(
    name_score: NameScore,
    address_score: AddressScore,
    config: MatchConfig,
) -> MatchResult:
    """Weight name and address scores and route to AUTO_MERGE, HITL_REVIEW or NO_MERGE."""
    combined = config.weight_name * name_score.score + config.weight_address * address_score.score
    if (
        address_score.score >= 1.0
        and name_score.surname_score >= 0.85
        and name_score.given_name_factor >= 0.7
    ):
        routing = "AUTO_MERGE"
    elif name_score.score < config.name_min:
        routing = "NO_MERGE"
    elif address_score.score < config.address_min:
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


ORGANIZATION_REVIEW = 0.75


@dataclass(frozen=True, slots=True)
class Organization:
    """An organization as matching sees it: ``name_key`` from ``organization_key``, ``vat_id`` from ``vat_key``."""

    name_key: str
    vat_id: str = ""
    country: str = ""
    postcode: str = ""
    city: str = ""
    address_ref: str | None = None


@dataclass(frozen=True, slots=True)
class OrganizationMatch:
    routing: str
    score: float
    reason: str


def score_organization(query: Organization, candidate: Organization) -> OrganizationMatch:
    """Same VAT ID is a MATCH, two different VAT IDs are NONE; otherwise only the same name key at the same place is a MATCH, a similar one is a REVIEW."""
    if query.vat_id and candidate.vat_id:
        if query.vat_id == candidate.vat_id:
            return OrganizationMatch("MATCH", 1.0, "vat_id")
        return OrganizationMatch("NONE", 0.0, "vat_id_conflict")
    name = max(
        jaro_winkler(query.name_key, candidate.name_key),
        jaro_winkler(
            " ".join(sorted(query.name_key.split())), " ".join(sorted(candidate.name_key.split()))
        ),
    )
    address = score_address(
        bool(query.address_ref) and query.address_ref == candidate.address_ref,
        canonical_token(query.city),
        canonical_token(query.postcode),
        canonical_token(query.country),
        canonical_token(candidate.city),
        canonical_token(candidate.postcode),
        canonical_token(candidate.country),
    ).score
    score = 0.7 * name + 0.3 * address
    if name == 1.0 and address >= 0.8:
        return OrganizationMatch("MATCH", score, "name_address")
    return OrganizationMatch(
        "REVIEW" if score >= ORGANIZATION_REVIEW else "NONE", score, "name_address"
    )
