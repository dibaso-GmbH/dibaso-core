"""Join safety, classification gates, and deterministic approval rules."""

from dataclasses import dataclass

from dibaso_query_contracts.models import (
    FieldClassification,
    QueryClass,
    QuerySpec,
    RelationshipCatalogEntry,
)


@dataclass(frozen=True)
class ValidationResult:
    violations: list[str]
    approval_method: str

    @property
    def passed(self) -> bool:
        return not self.violations


def validate_spec(
    spec: QuerySpec,
    *,
    declared_relationships: dict[str, RelationshipCatalogEntry] | None = None,
    is_first_financial_access: bool = False,
    prior_version_diff: str | None = None,
) -> ValidationResult:
    """Approval method is REJECTED, HUMAN_HITL, AUTO_RULE or DETERMINISTIC_CHECK."""
    rels = declared_relationships or {}
    financial = spec.classification == FieldClassification.FINANCIAL_SENSITIVE
    expansion = spec.query_class == QueryClass.RELATIONSHIP_EXPANSION
    depth = sum(rels[p].depth_cost for p in spec.join_paths if p in rels)
    violations = [
        f"Join path '{p}' not found in relationship catalog"
        for p in spec.join_paths
        if p not in rels
    ]
    if depth > 3:
        violations.append(f"Total join depth {depth} exceeds max 3")
    if financial and not spec.required_capabilities:
        violations.append("FINANCIAL_SENSITIVE query requires at least one required_capability")
    if expansion and not spec.join_paths:
        violations.append("relationship_expansion query must declare join_paths")

    if violations:
        method = "REJECTED"
    elif (
        (is_first_financial_access and financial)
        or (expansion and depth > 2)
        or prior_version_diff == "structural"
    ):
        method = "HUMAN_HITL"
    elif (
        spec.query_class in (QueryClass.LOOKUP, QueryClass.DETAIL, QueryClass.LIST)
        and not spec.join_paths
        and not financial
        and prior_version_diff in (None, "additive")
    ):
        method = "AUTO_RULE"
    else:
        method = "DETERMINISTIC_CHECK"
    return ValidationResult(violations, method)
