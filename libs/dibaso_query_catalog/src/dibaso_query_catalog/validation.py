"""Join safety, classification gates, and deterministic approval rules."""

from __future__ import annotations


from dataclasses import dataclass, field

from dibaso_query_contracts.models import (
    FieldClassification,
    QueryClass,
    RelationshipCatalogEntry,
)
from dibaso_query_contracts.specs import QuerySpecV1


@dataclass
class ValidationResult:
    """Result of query spec validation."""

    passed: bool
    violations: list[str] = field(default_factory=list)
    approval_method: str = "PENDING"
    depth_cost_total: int = 0


def validate_spec(
    spec: QuerySpecV1,
    *,
    declared_relationships: dict[str, RelationshipCatalogEntry] | None = None,
    max_join_depth: int = 3,
    is_first_financial_access: bool = False,
    prior_version_diff: str | None = None,
) -> ValidationResult:
    """Validate a query spec against safety and classification rules.

    Returns a ValidationResult with pass/fail, violations, and recommended
    approval method.
    """
    violations: list[str] = []
    rels = declared_relationships or {}
    depth_total = 0

    # Rule 1: Every declared join_path must exist in relationship catalog
    for path_id in spec.join_paths:
        if path_id not in rels:
            violations.append(f"Join path '{path_id}' not found in relationship catalog")
        else:
            depth_total += rels[path_id].depth_cost

    # Rule 2: Depth cost check
    if depth_total > max_join_depth:
        violations.append(
            f"Total join depth {depth_total} exceeds max {max_join_depth}"
        )

    # Rule 3: Classification metadata must be present
    if not spec.classification:
        violations.append("Missing classification on query spec")

    # Rule 4: Financial data requires capabilities
    if spec.classification == FieldClassification.FINANCIAL_SENSITIVE:
        if not spec.required_capabilities:
            violations.append(
                "FINANCIAL_SENSITIVE query requires at least one required_capability"
            )

    # Rule 5: relationship_expansion must declare depth explicitly
    if spec.query_class == QueryClass.RELATIONSHIP_EXPANSION:
        if not spec.join_paths:
            violations.append(
                "relationship_expansion query must declare join_paths"
            )

    result = ValidationResult(
        passed=len(violations) == 0,
        violations=violations,
        depth_cost_total=depth_total,
    )

    # Determine approval method
    if violations:
        result.approval_method = "REJECTED"
    else:
        result.approval_method = _determine_approval(
            spec,
            depth_total=depth_total,
            is_first_financial_access=is_first_financial_access,
            prior_version_diff=prior_version_diff,
        )

    return result


def _determine_approval(
    spec: QuerySpecV1,
    *,
    depth_total: int,
    is_first_financial_access: bool,
    prior_version_diff: str | None,
) -> str:
    """Determine the approval method for a passing spec."""

    # HUMAN_HITL conditions
    if is_first_financial_access and spec.classification == FieldClassification.FINANCIAL_SENSITIVE:
        return "HUMAN_HITL"
    if spec.query_class == QueryClass.RELATIONSHIP_EXPANSION and depth_total > 2:
        return "HUMAN_HITL"
    if prior_version_diff == "structural":
        return "HUMAN_HITL"

    # AUTO_RULE conditions
    if (
        spec.query_class in (QueryClass.LOOKUP, QueryClass.DETAIL, QueryClass.LIST)
        and not spec.join_paths
        and spec.classification != FieldClassification.FINANCIAL_SENSITIVE
        and prior_version_diff in (None, "additive")
    ):
        return "AUTO_RULE"

    # DETERMINISTIC_CHECK (default for safe joins)
    return "DETERMINISTIC_CHECK"
