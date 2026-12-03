from __future__ import annotations

from typing import Any

STANDARD_TEST_SUITE = [
    {
        "name": "framework_rls_isolation",
        "type": "integration",
        "source": "tests/integration/test_rls_isolation.py",
        "description": "Verify tenant isolation remains intact under PostgreSQL RLS.",
    },
    {
        "name": "framework_inventory_scenario",
        "type": "integration",
        "source": "tests/integration/test_inventory_scenario.py",
        "description": "Verify the reference inventory process scenario still balances correctly.",
    },
    {
        "name": "framework_master_data_duplicate_detection",
        "type": "integration",
        "source": "tests/integration/test_master_data_example.py",
        "description": "Verify deduplicated party/location behaviour remains stable.",
    },
]


def _is_additive_sql(sql_text: str) -> bool:
    normalized = sql_text.upper()
    destructive_tokens = [
        " DROP ",
        "DROP COLUMN",
        "DROP TABLE",
        "ALTER COLUMN",
        "RENAME COLUMN",
        "DELETE FROM",
        "TRUNCATE ",
    ]
    return not any(token in normalized for token in destructive_tokens)


def build_zero_downtime_delivery_pipeline(
    *,
    extension_id: str,
    sql_migration_file: str,
    sql_text: str,
    generated_tests: list[dict[str, Any]],
    execution_plan: dict[str, Any],
    standard_suite: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    standard_suite = standard_suite or STANDARD_TEST_SUITE
    hard_conflicts = [
        c for c in execution_plan.get("conflicts", []) if c.get("severity") == "ERROR"
    ]
    additive_only = _is_additive_sql(sql_text)

    auto_promote = additive_only and not hard_conflicts

    return {
        "strategy": "preview_clone_apply_validate_promote",
        "extension_id": extension_id,
        "preview_environment": {
            "kind": "isolated_database_clone",
            "factory": "dibaso_testkit.PostgresTestEnvFactory",
            "clone_source": "dibaso_template",
        },
        "migration": {
            "file": sql_migration_file,
            "classification": "ADDITIVE" if additive_only else "REQUIRES_MANUAL_REVIEW",
            "zero_downtime_eligible": additive_only,
        },
        "validation": {
            "hard_conflicts": hard_conflicts,
            "standard_test_suite": standard_suite,
            "extension_test_suite": generated_tests,
            "all_tests_must_pass": True,
        },
        "promotion_policy": {
            "mode": "AUTO_IF_LOW_RISK_ELSE_HITL",
            "auto_promote_when": {
                "migration_is_additive": True,
                "hard_conflict_count": 0,
                "all_standard_tests_passed": True,
                "all_extension_tests_passed": True,
            },
            "requires_human_review_when": {
                "migration_is_additive": False,
                "hard_conflict_count_gt": 0,
            },
            "auto_promote_default_for_this_example": auto_promote,
        },
        "production_rollout": {
            "mode": "ONLINE",
            "steps": [
                "apply additive migration",
                "refresh metadata cache",
                "refresh API/tool schema cache",
                "refresh UI schema cache",
                "mark extension active",
            ],
            "expected_downtime": "virtually_zero",
        },
    }
