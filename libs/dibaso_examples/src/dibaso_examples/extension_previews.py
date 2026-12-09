"""Previews of the customer extension packages under examples/ (notes, LinkedIn, bank accounts, notes+LinkedIn bundle) and their routes."""

import json
from copy import deepcopy
from pathlib import Path
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from dibaso_composition.activator import STANDARD_TEST_SUITE
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .extensions_model import ExtensionManifest, ExtensionPatch, build_execution_plan

EXAMPLES = Path(__file__).resolve().parents[4] / "examples"
DESTRUCTIVE_SQL = (
    " DROP ",
    "DROP COLUMN",
    "DROP TABLE",
    "ALTER COLUMN",
    "RENAME COLUMN",
    "DELETE FROM",
    "TRUNCATE ",
)
PROFILE_EXT = {"storage_target": "mdm.customer_profile_ext", "nullable": True}

router = APIRouter(
    prefix="/v1/examples/extensions",
    tags=["examples", "extensions"],
    dependencies=[Depends(get_security_context)],
)


def _manifest(
    extension_id: str, description: str, priority: int, *patches: tuple, after: tuple = ()
) -> ExtensionManifest:
    return ExtensionManifest(
        extension_id=extension_id,
        version="1.0.0",
        description=description,
        after=list(after),
        priority=priority,
        patches=[ExtensionPatch(extension_id, *patch) for patch in patches],
    )


def _ui(form: str, section: str, control: str, label: str, anchor: str, order_hint: int) -> tuple:
    payload = {
        "control_key": control,
        "label": label,
        "anchor_control": anchor,
        "insert_mode": "after",
    }
    return "ui", {"form_key": form, "section_key": section}, payload, order_hint


MANIFESTS = {
    m.extension_id: m
    for m in (
        _manifest(
            "customer-notes",
            "Adds an internal-only customer notes field in the customer logistics section.",
            100,
            (
                "field",
                {"entity_key": "customer", "field_key": "notes"},
                {"data_type": "text", **PROFILE_EXT},
            ),
            _ui(
                "customer_detail",
                "delivery_logistics",
                "notes",
                "Notes",
                "delivery_instructions",
                20,
            ),
            (
                "tool",
                {"tool_name": "update_customer", "field_key": "notes"},
                {"type": "string", "required": False},
            ),
        ),
        _manifest(
            "customer-logistics-banner",
            "Adds a logistics factbox/banner to the same section without overwriting the notes field.",
            120,
            _ui(
                "customer_detail",
                "delivery_logistics",
                "shipping_ramp_hint",
                "Shipping Ramp Hint",
                "delivery_instructions",
                30,
            ),
            after=("customer-notes",),
        ),
        _manifest(
            "customer-notes-richtext-conflict",
            "Intentionally conflicting extension for documentation and tests.",
            110,
            (
                "field",
                {"entity_key": "customer", "field_key": "notes"},
                {"data_type": "richtext", **PROFILE_EXT},
            ),
        ),
        _manifest(
            "customer-linkedin-profile",
            "Adds an internal-only LinkedIn Profile URL field to the customer detail contact section.",
            110,
            (
                "field",
                {"entity_key": "customer", "field_key": "linkedin_profile_url"},
                {"data_type": "url", **PROFILE_EXT},
            ),
            _ui(
                "customer_detail",
                "contact_information",
                "linkedin_profile_url",
                "LinkedIn Profile URL",
                "email",
                10,
            ),
            (
                "tool",
                {"tool_name": "update_customer", "field_key": "linkedin_profile_url"},
                {"type": "string", "required": False, "format": "uri"},
            ),
        ),
        _manifest(
            "customer-contact-links-badge",
            "Adds a contact links factbox in the same section to demonstrate concurrence.",
            130,
            _ui(
                "customer_detail",
                "contact_information",
                "contact_links_badge",
                "Contact Links",
                "email",
                20,
            ),
            after=("customer-linkedin-profile",),
        ),
        _manifest(
            "party-bank-accounts",
            "Adds a master-data aggregate for customer and vendor bank accounts.",
            140,
            (
                "field",
                {"entity_key": "bank_account", "field_key": "_aggregate_root"},
                {"data_type": "aggregate", "storage_target": "mdm.bank_account", "nullable": False},
            ),
            _ui(
                "customer_detail",
                "bank_accounts_tab",
                "bank_accounts_tab",
                "Bank Accounts",
                "general",
                30,
            ),
            _ui(
                "vendor_detail",
                "bank_accounts_tab",
                "bank_accounts_tab",
                "Bank Accounts",
                "general",
                30,
            ),
            (
                "tool",
                {"tool_name": "create_bank_account", "field_key": "iban"},
                {"type": "string", "required": False},
            ),
            after=("customer-notes", "customer-linkedin-profile"),
        ),
    )
}

CHANGE_REQUESTS = {
    "customer-notes": {
        "change_type": "add_field",
        "target_entity": "customer",
        "physical_target": "mdm.customer_profile_ext",
        "field": {
            "name": "notes",
            "label": "Notes",
            "type": "text",
            "required": False,
            "default": None,
            "multiline": True,
            "max_length": 2000,
        },
        "placement": {
            "form": "customer_detail",
            "section": "delivery_logistics",
            "position": "after.delivery_instructions",
        },
        "visibility": {
            "internal_roles_can_view": True,
            "internal_roles_can_edit": True,
            "customer_portal_visible": False,
            "vendor_portal_visible": False,
            "group_reports_visible": False,
        },
        "list_behavior": {"show_in_default_list": False, "filterable": False, "sortable": False},
        "search_behavior": {"full_text_search": False, "knowledge_plane_indexing": False},
        "tests_required": [
            "schema_roundtrip",
            "api_roundtrip",
            "ui_render",
            "portal_hidden",
            "migration_additive",
        ],
    },
    "customer-linkedin-profile": {
        "change_type": "add_field",
        "target_entity": "customer",
        "physical_target": "mdm.customer_profile_ext",
        "field": {
            "name": "linkedin_profile_url",
            "label": "LinkedIn Profile URL",
            "type": "url",
            "required": False,
            "default": None,
            "multiline": False,
            "max_length": 512,
        },
        "placement": {
            "form": "customer_detail",
            "section": "contact_information",
            "position": "after.email",
        },
        "visibility": {
            "internal_roles_can_view": True,
            "internal_roles_can_edit": True,
            "customer_portal_visible": False,
            "vendor_portal_visible": False,
            "group_reports_visible": False,
        },
        "list_behavior": {"show_in_default_list": False, "filterable": False, "sortable": False},
        "search_behavior": {"full_text_search": False, "knowledge_plane_indexing": False},
        "validation": {"kind": "url", "preferred_host_contains": "linkedin.com"},
        "tests_required": [
            "schema_roundtrip",
            "api_roundtrip",
            "ui_render",
            "validation_invalid_url_rejected",
            "portal_hidden",
            "migration_additive",
        ],
    },
    "party-bank-accounts": {
        "change_type": "add_submodel_extension",
        "target_entity": ["customer", "vendor"],
        "logical_extension": "party-bank-accounts",
        "scope": "master_data_only",
        "summary": "Add customer and vendor bank-account master data with optional external validation, direct debit mandates, provider links, and reconciliation metadata.",
        "requirements": {
            "multiple_bank_accounts_per_party": True,
            "store_iban_and_bic": True,
            "default_account_flag": True,
            "direct_debit_enabled": True,
            "mandate_details": True,
            "payment_provider_links": ["PAYPAL", "VISA", "REVOLUT", "CARD_ACQUIRER"],
            "reconciliation_master_data": True,
            "external_validation_best_effort": True,
            "portal_visibility": "hidden",
        },
        "tests_required": [
            "schema_tables_exist",
            "api_roundtrip_create_bank_account",
            "local_validation_iban_bic",
            "external_validation_warning_only",
            "ui_tabs_present",
            "portal_hidden",
            "default_account_uniqueness",
            "extension_concurrence",
            "migration_additive",
        ],
    },
}

FIELD_PREVIEWS = {
    "customer-notes": {
        "package": "customer_notes_extension",
        "manifests": ("customer-notes", "customer-logistics-banner"),
        "prompt_terms": (("customer",), ("notes",)),
    },
    "customer-linkedin": {
        "package": "customer_linkedin_extension",
        "manifests": ("customer-linkedin-profile", "customer-contact-links-badge"),
        "prompt_terms": (("linkedin",), ("customer", "contact")),
    },
}


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _artifacts(package: Path, kind: str) -> list[dict[str, Any]]:
    return [
        {"file": f"{kind}/{p.name}", "content": _json(p)}
        for p in sorted((package / kind).glob("*.json"))
    ]


def _sql_migration(package: Path) -> dict[str, str]:
    path = next((package / "sql").glob("*.sql"))
    return {"file": f"sql/{path.name}", "content": path.read_text(encoding="utf-8")}


def _plan(extension_ids: list[str], user_overrides: list[tuple[str, str]] | None) -> dict[str, Any]:
    return build_execution_plan(
        [MANIFESTS[e] for e in extension_ids], user_overrides=user_overrides
    ).to_dict()


def _delivery_pipeline(
    extension_id: str, sql_file: str, sql_text: str, generated_tests: list, plan: dict
) -> dict[str, Any]:
    hard_conflicts = [c for c in plan["conflicts"] if c["severity"] == "ERROR"]
    additive = not any(token in sql_text.upper() for token in DESTRUCTIVE_SQL)
    return {
        "strategy": "preview_clone_apply_validate_promote",
        "extension_id": extension_id,
        "preview_environment": {
            "kind": "isolated_database_clone",
            "factory": "dibaso_testkit.PostgresTestEnvFactory",
            "clone_source": "dibaso_template",
        },
        "migration": {
            "file": sql_file,
            "classification": "ADDITIVE" if additive else "REQUIRES_MANUAL_REVIEW",
            "zero_downtime_eligible": additive,
        },
        "validation": {
            "hard_conflicts": hard_conflicts,
            "standard_test_suite": STANDARD_TEST_SUITE,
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
            "auto_promote_default_for_this_example": additive and not hard_conflicts,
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


def build_field_preview(
    name: str,
    user_overrides: list[tuple[str, str]] | None = None,
    include_conflict_example: bool = False,
) -> dict[str, Any]:
    spec = FIELD_PREVIEWS[name]
    package = EXAMPLES / spec["package"]
    extension_id = spec["manifests"][0]
    extension_ids = [
        *spec["manifests"],
        *(["customer-notes-richtext-conflict"] if include_conflict_example else []),
    ]
    plan = _plan(extension_ids, user_overrides)
    sql = _sql_migration(package)
    tests = _json(package / "tests" / "generated_test_plan.json")["tests"]
    return {
        "change_request": deepcopy(CHANGE_REQUESTS[extension_id]),
        "metadata_patches": _artifacts(package, "metadata"),
        "sql_migration": sql,
        "ui_schema_diff": _artifacts(package, "ui")[0],
        "mcp_tool_diffs": _artifacts(package, "mcp"),
        "generated_tests": tests,
        "delivery_pipeline": _delivery_pipeline(
            extension_id, sql["file"], sql["content"], tests, plan
        ),
        "extension_manifests": [
            {
                k: getattr(MANIFESTS[e], k)
                for k in (
                    "extension_id",
                    "version",
                    "description",
                    "dependencies",
                    "before",
                    "after",
                    "priority",
                )
            }
            for e in extension_ids
        ],
        "execution_plan": plan,
    }


def build_bank_accounts_preview(
    user_overrides: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    package = EXAMPLES / "customer_vendor_bank_accounts_extension"
    pipeline = _json(package / "deployment" / "prod_promotion.plan.json")
    return {
        "change_request": deepcopy(CHANGE_REQUESTS["party-bank-accounts"]),
        "extension_manifest": _json(package / "extension.bundle.manifest.json"),
        "execution_plan": _plan(
            ["customer-notes", "customer-linkedin-profile", "party-bank-accounts"], user_overrides
        ),
        "metadata_patches": _artifacts(package, "metadata"),
        "sql_migration": _sql_migration(package),
        "ui_schema_diffs": _artifacts(package, "ui"),
        "mcp_tool_diffs": _artifacts(package, "mcp"),
        "generated_tests": _json(package / "tests" / "generated_test_plan.json"),
        "delivery_pipeline": pipeline,
        "summary": {
            "message": "The bank-accounts extension is additive and zero-downtime eligible, but defaults to HITL promotion because it introduces sensitive financial master data and new validation integrations.",
            "zero_downtime_eligible": pipeline["migration"]["zero_downtime_eligible"],
            "auto_promote": pipeline["promotion_policy"]["auto_promote_default_for_this_example"],
        },
    }


def build_bundle_preview(user_overrides: list[tuple[str, str]] | None = None) -> dict[str, Any]:
    plan = _plan(["customer-notes", "customer-linkedin-profile"], user_overrides)
    migrations = [
        _sql_migration(EXAMPLES / p)
        for p in ("customer_notes_extension", "customer_linkedin_extension")
    ]
    pipeline = _delivery_pipeline(
        "customer-bundle",
        ", ".join(m["file"] for m in migrations),
        "".join(m["content"] for m in migrations),
        [
            {"name": "standard_suite", "description": "Run framework standard regression suite."},
            {
                "name": "customer_notes_example_suite",
                "description": "Run customer notes generated tests.",
            },
            {
                "name": "customer_linkedin_example_suite",
                "description": "Run customer LinkedIn Profile URL generated tests.",
            },
        ],
        plan,
    )
    return {
        "change_requests": [
            deepcopy(CHANGE_REQUESTS["customer-notes"]),
            deepcopy(CHANGE_REQUESTS["customer-linkedin-profile"]),
        ],
        "extension_order": plan["extension_order"],
        "execution_plan": plan,
        "delivery_pipeline": pipeline,
        "summary": {
            "message": "Both customer extensions concur safely. They target different field keys and UI sections, so they can be previewed, tested, and promoted together with virtually zero downtime.",
            "zero_downtime_eligible": pipeline["migration"]["zero_downtime_eligible"],
        },
    }


class PromptRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    include_conflict_example: bool = False
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


class BundlePromptRequest(BaseModel):
    messages: list[str] = Field(min_length=2)
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


def _require_terms(text: str, terms: tuple[tuple[str, ...], ...]) -> None:
    if not all(any(term in text.lower() for term in group) for group in terms):
        raise AppError("EXAMPLE_PROMPT_UNSUPPORTED")


@router.get("/customer-notes/spec")
@log_call("customer_notes_spec")
async def customer_notes_spec() -> dict[str, Any]:
    return build_field_preview("customer-notes")


@router.get("/customer-linkedin/spec")
@log_call("customer_linkedin_spec")
async def customer_linkedin_spec() -> dict[str, Any]:
    return build_field_preview("customer-linkedin")


@router.get("/customer-vendor-bank-accounts/spec")
@log_call("customer_vendor_bank_accounts_spec")
async def customer_vendor_bank_accounts_spec() -> dict[str, Any]:
    return build_bank_accounts_preview()


@router.get("/customer-bundle/spec")
@log_call("customer_bundle_spec")
async def customer_bundle_spec() -> dict[str, Any]:
    return build_bundle_preview()


@router.post("/customer-notes/from-prompt")
@log_call("customer_notes_from_prompt")
async def customer_notes_from_prompt(body: PromptRequest) -> dict[str, Any]:
    _require_terms(body.message, FIELD_PREVIEWS["customer-notes"]["prompt_terms"])
    return {
        "status": "preview_ready",
        "message": "Generated metadata, migration, UI diff, MCP diff, and execution plan for customer notes.",
        "preview": build_field_preview(
            "customer-notes", body.user_overrides, body.include_conflict_example
        ),
    }


@router.post("/customer-linkedin/from-prompt")
@log_call("customer_linkedin_from_prompt")
async def customer_linkedin_from_prompt(body: PromptRequest) -> dict[str, Any]:
    _require_terms(body.message, FIELD_PREVIEWS["customer-linkedin"]["prompt_terms"])
    return {
        "status": "preview_ready",
        "message": "Generated metadata, migration, UI diff, MCP diff, tests, and zero-downtime delivery plan for customer LinkedIn Profile URL.",
        "preview": build_field_preview("customer-linkedin", body.user_overrides),
    }


@router.post("/customer-vendor-bank-accounts/from-prompt")
@log_call("customer_vendor_bank_accounts_from_prompt")
async def customer_vendor_bank_accounts_from_prompt(body: PromptRequest) -> dict[str, Any]:
    return {
        "status": "preview_ready",
        "prompt": body.message,
        "preview": build_bank_accounts_preview(body.user_overrides),
    }


@router.post("/customer-bundle/from-prompts")
@log_call("customer_bundle_from_prompts")
async def customer_bundle_from_prompts(body: BundlePromptRequest) -> dict[str, Any]:
    _require_terms(" ".join(body.messages), (("notes",), ("linkedin",), ("customer",)))
    return {
        "status": "preview_ready",
        "message": "Bundle preview generated. Both extensions concur and are zero-downtime eligible after standard-suite validation.",
        "preview": build_bundle_preview(body.user_overrides),
    }
