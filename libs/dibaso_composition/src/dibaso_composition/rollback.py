from __future__ import annotations


def explain_rollback_policy() -> dict[str, str]:
    return {
        "policy": "deactivate_feature_keep_schema",
        "reason": (
            "Most dibaso extensions are additive. Runtime rollback should generally disable the feature "
            "and retain schema compatibility, rather than dropping newly added tables/columns in production."
        ),
    }
