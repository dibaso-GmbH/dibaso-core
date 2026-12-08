from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .customer_linkedin_extension import _customer_linkedin_manifest
from .customer_notes_extension import _customer_notes_manifest
from .extensions_model import ExtensionManifest, ExtensionPatch, build_execution_plan

router = APIRouter(
    prefix="/v1/examples/extensions",
    tags=["examples", "extensions"],
    dependencies=[Depends(get_security_context)],
)  # allowed-prefix-dup: disjoint endpoints under shared base

EXAMPLES_ROOT = (
    Path(__file__).resolve().parents[4] / "examples" / "customer_vendor_bank_accounts_extension"
)

CHANGE_REQUEST = {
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
}


def _bank_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="party-bank-accounts",
        version="1.0.0",
        description="Adds a master-data aggregate for customer and vendor bank accounts.",
        after=["customer-notes", "customer-linkedin-profile"],
        priority=140,
        patches=[
            ExtensionPatch(
                patch_id="party-bank-accounts.entity.bank_account",
                extension_id="party-bank-accounts",
                kind="field",
                target={"entity_key": "bank_account", "field_key": "_aggregate_root"},
                payload={
                    "data_type": "aggregate",
                    "storage_target": "mdm.bank_account",
                    "nullable": False,
                },
            ),
            ExtensionPatch(
                patch_id="party-bank-accounts.ui.customer_tab",
                extension_id="party-bank-accounts",
                kind="ui",
                target={"form_key": "customer_detail", "section_key": "bank_accounts_tab"},
                payload={
                    "control_key": "bank_accounts_tab",
                    "label": "Bank Accounts",
                    "anchor_control": "general",
                    "insert_mode": "after",
                },
                order_hint=30,
            ),
            ExtensionPatch(
                patch_id="party-bank-accounts.ui.vendor_tab",
                extension_id="party-bank-accounts",
                kind="ui",
                target={"form_key": "vendor_detail", "section_key": "bank_accounts_tab"},
                payload={
                    "control_key": "bank_accounts_tab",
                    "label": "Bank Accounts",
                    "anchor_control": "general",
                    "insert_mode": "after",
                },
                order_hint=30,
            ),
            ExtensionPatch(
                patch_id="party-bank-accounts.tool.create_bank_account",
                extension_id="party-bank-accounts",
                kind="tool",
                target={"tool_name": "create_bank_account", "field_key": "iban"},
                payload={"type": "string", "required": False},
            ),
        ],
    )


def _load_json(path: Path) -> Any:
    import json

    return json.loads(path.read_text(encoding="utf-8"))


def build_customer_vendor_bank_accounts_example(
    user_overrides: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    manifests = [_customer_notes_manifest(), _customer_linkedin_manifest(), _bank_manifest()]
    plan = build_execution_plan(manifests, user_overrides=user_overrides)

    metadata_files = sorted((EXAMPLES_ROOT / "metadata").glob("*.json"))
    ui_files = sorted((EXAMPLES_ROOT / "ui").glob("*.json"))
    mcp_files = sorted((EXAMPLES_ROOT / "mcp").glob("*.json"))

    delivery_pipeline = _load_json(EXAMPLES_ROOT / "deployment" / "prod_promotion.plan.json")
    generated_tests = _load_json(EXAMPLES_ROOT / "tests" / "generated_test_plan.json")
    manifest_json = _load_json(EXAMPLES_ROOT / "extension.bundle.manifest.json")

    return {
        "change_request": deepcopy(CHANGE_REQUEST),
        "extension_manifest": manifest_json,
        "execution_plan": plan.to_dict(),
        "metadata_patches": [
            {"file": f"metadata/{p.name}", "content": _load_json(p)} for p in metadata_files
        ],
        "sql_migration": {
            "file": "sql/20260226_0003_create_party_bank_accounts_tables.sql",
            "content": (
                EXAMPLES_ROOT / "sql" / "20260226_0003_create_party_bank_accounts_tables.sql"
            ).read_text(encoding="utf-8"),
        },
        "ui_schema_diffs": [{"file": f"ui/{p.name}", "content": _load_json(p)} for p in ui_files],
        "mcp_tool_diffs": [{"file": f"mcp/{p.name}", "content": _load_json(p)} for p in mcp_files],
        "generated_tests": generated_tests,
        "delivery_pipeline": delivery_pipeline,
        "summary": {
            "message": "The bank-accounts extension is additive and zero-downtime eligible, but defaults to HITL promotion because it introduces sensitive financial master data and new validation integrations.",
            "zero_downtime_eligible": delivery_pipeline["migration"]["zero_downtime_eligible"],
            "auto_promote": delivery_pipeline["promotion_policy"][
                "auto_promote_default_for_this_example"
            ],
        },
    }


class PromptRequest(BaseModel):
    message: str = Field(min_length=5, max_length=4000)


@router.get("/customer-vendor-bank-accounts/spec")
@log_call("customer_vendor_bank_accounts_spec")
async def customer_vendor_bank_accounts_spec() -> dict[str, Any]:
    return build_customer_vendor_bank_accounts_example()


@router.post("/customer-vendor-bank-accounts/from-prompt")
@log_call("customer_vendor_bank_accounts_from_prompt")
async def customer_vendor_bank_accounts_from_prompt(body: PromptRequest) -> dict[str, Any]:
    preview = build_customer_vendor_bank_accounts_example()
    return {
        "status": "preview_ready",
        "prompt": body.message,
        "preview": preview,
    }
