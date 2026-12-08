from __future__ import annotations

from copy import deepcopy
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .extension_pipeline import build_zero_downtime_delivery_pipeline
from .extensions_model import ExtensionManifest, ExtensionPatch, build_execution_plan

router = APIRouter(
    prefix="/v1/examples/extensions",
    tags=["examples", "extensions"],
    dependencies=[Depends(get_security_context)],
)  # allowed-prefix-dup: disjoint endpoints under shared base


CHANGE_REQUEST = {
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
    "list_behavior": {
        "show_in_default_list": False,
        "filterable": False,
        "sortable": False,
    },
    "search_behavior": {
        "full_text_search": False,
        "knowledge_plane_indexing": False,
    },
    "validation": {
        "kind": "url",
        "preferred_host_contains": "linkedin.com",
    },
    "tests_required": [
        "schema_roundtrip",
        "api_roundtrip",
        "ui_render",
        "validation_invalid_url_rejected",
        "portal_hidden",
        "migration_additive",
    ],
}

METADATA_PATCHES = [
    {
        "file": "metadata/0001_entity_field.customer.linkedin_profile_url.json",
        "content": {
            "entity_key": "customer",
            "field_key": "linkedin_profile_url",
            "label": "LinkedIn Profile URL",
            "storage_class": "stable_companion",
            "physical_table": "mdm.customer_profile_ext",
            "physical_column": "linkedin_profile_url",
            "data_type": "url",
            "nullable": True,
            "widget": "url",
            "max_length": 512,
            "default_projection": False,
            "portal_visibility": {
                "customer": False,
                "vendor": False,
            },
        },
    },
    {
        "file": "metadata/0002_ui_patch.customer_detail.linkedin_profile_url.json",
        "content": {
            "form_key": "customer_detail",
            "section_key": "contact_information",
            "insert_mode": "after",
            "anchor_control": "email",
            "control_key": "linkedin_profile_url",
            "label": "LinkedIn Profile URL",
            "widget": "url",
        },
    },
    {
        "file": "metadata/0003_security.customer.linkedin_profile_url.json",
        "content": {
            "entity_key": "customer",
            "field_key": "linkedin_profile_url",
            "visible_to_internal": True,
            "editable_by_internal": True,
            "visible_to_customer_portal": False,
            "visible_to_vendor_portal": False,
            "visible_to_group_reports": False,
        },
    },
    {
        "file": "metadata/0004_validation.customer.linkedin_profile_url.json",
        "content": {
            "entity_key": "customer",
            "field_key": "linkedin_profile_url",
            "validators": [
                {"type": "uri"},
                {"type": "host_contains", "value": "linkedin.com"},
            ],
        },
    },
    {
        "file": "metadata/0005_tests.customer.linkedin_profile_url.json",
        "content": {
            "generated_tests": [
                "schema_roundtrip",
                "api_roundtrip",
                "ui_render",
                "validation_invalid_url_rejected",
                "portal_hidden",
                "migration_additive",
            ]
        },
    },
]

SQL_MIGRATION = {
    "file": "sql/20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.sql",
    "content": "ALTER TABLE mdm.customer_profile_ext\nADD COLUMN IF NOT EXISTS linkedin_profile_url text NULL;\n",
}

UI_SCHEMA_DIFF = {
    "file": "ui/customer_detail.ui.diff.json",
    "content": {
        "form": "customer_detail",
        "patch": {
            "section": "contact_information",
            "insert_after": "email",
            "field": {
                "key": "linkedin_profile_url",
                "label": "LinkedIn Profile URL",
                "widget": "url",
                "placeholder": "https://www.linkedin.com/in/...",
            },
        },
    },
}

MCP_TOOL_DIFFS = [
    {
        "file": "mcp/customer.update.tool.diff.json",
        "content": {
            "tool": "update_customer",
            "change": {
                "action": "add_input_field",
                "field": {
                    "name": "linkedin_profile_url",
                    "type": "string",
                    "format": "uri",
                    "required": False,
                    "maxLength": 512,
                    "description": "Internal-only LinkedIn profile URL for the customer account or primary contact.",
                },
            },
        },
    },
    {
        "file": "mcp/customer.read.tool.diff.json",
        "content": {
            "tool": "get_customer",
            "change": {
                "action": "add_output_field",
                "field": {
                    "name": "linkedin_profile_url",
                    "type": "string",
                    "format": "uri",
                    "visibility": "internal_only",
                },
            },
        },
    },
]

GENERATED_TEST_CASES = [
    {
        "name": "schema_roundtrip",
        "description": "The physical column exists and matches metadata.",
    },
    {
        "name": "api_roundtrip",
        "description": "Internal users can update and read LinkedIn Profile URL through the customer API.",
    },
    {
        "name": "ui_render",
        "description": "Customer detail UI renders LinkedIn Profile URL under Contact Information after email.",
    },
    {
        "name": "validation_invalid_url_rejected",
        "description": "Invalid non-URL values and non-LinkedIn hosts are rejected by validators.",
    },
    {
        "name": "portal_hidden",
        "description": "Customer and vendor portal responses must not include LinkedIn Profile URL.",
    },
    {
        "name": "migration_additive",
        "description": "Migration is additive and introduces no destructive changes.",
    },
]


def _customer_linkedin_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="customer-linkedin-profile",
        version="1.0.0",
        description="Adds an internal-only LinkedIn Profile URL field to the customer detail contact section.",
        priority=110,
        patches=[
            ExtensionPatch(
                patch_id="customer-linkedin-profile.field.linkedin_profile_url",
                extension_id="customer-linkedin-profile",
                kind="field",
                target={"entity_key": "customer", "field_key": "linkedin_profile_url"},
                payload={
                    "data_type": "url",
                    "storage_target": "mdm.customer_profile_ext",
                    "nullable": True,
                },
            ),
            ExtensionPatch(
                patch_id="customer-linkedin-profile.ui.linkedin_profile_url",
                extension_id="customer-linkedin-profile",
                kind="ui",
                target={"form_key": "customer_detail", "section_key": "contact_information"},
                payload={
                    "control_key": "linkedin_profile_url",
                    "label": "LinkedIn Profile URL",
                    "anchor_control": "email",
                    "insert_mode": "after",
                },
                order_hint=10,
            ),
            ExtensionPatch(
                patch_id="customer-linkedin-profile.tool.update_customer",
                extension_id="customer-linkedin-profile",
                kind="tool",
                target={"tool_name": "update_customer", "field_key": "linkedin_profile_url"},
                payload={"type": "string", "required": False, "format": "uri"},
            ),
        ],
    )


def _customer_contact_badge_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="customer-contact-links-badge",
        version="1.0.0",
        description="Adds a contact links factbox in the same section to demonstrate concurrence.",
        after=["customer-linkedin-profile"],
        priority=130,
        patches=[
            ExtensionPatch(
                patch_id="customer-contact-links-badge.ui.linkedin_badge",
                extension_id="customer-contact-links-badge",
                kind="ui",
                target={"form_key": "customer_detail", "section_key": "contact_information"},
                payload={
                    "control_key": "contact_links_badge",
                    "label": "Contact Links",
                    "anchor_control": "email",
                    "insert_mode": "after",
                },
                order_hint=20,
            ),
        ],
    )


def build_customer_linkedin_example(
    user_overrides: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    manifests = [_customer_linkedin_manifest(), _customer_contact_badge_manifest()]
    plan = build_execution_plan(manifests, user_overrides=user_overrides)
    delivery_pipeline = build_zero_downtime_delivery_pipeline(
        extension_id="customer-linkedin-profile",
        sql_migration_file=SQL_MIGRATION["file"],
        sql_text=SQL_MIGRATION["content"],
        generated_tests=deepcopy(GENERATED_TEST_CASES),
        execution_plan=plan.to_dict(),
    )
    return {
        "change_request": deepcopy(CHANGE_REQUEST),
        "metadata_patches": deepcopy(METADATA_PATCHES),
        "sql_migration": deepcopy(SQL_MIGRATION),
        "ui_schema_diff": deepcopy(UI_SCHEMA_DIFF),
        "mcp_tool_diffs": deepcopy(MCP_TOOL_DIFFS),
        "generated_tests": deepcopy(GENERATED_TEST_CASES),
        "extension_manifests": [
            {
                "extension_id": m.extension_id,
                "version": m.version,
                "description": m.description,
                "dependencies": m.dependencies,
                "before": m.before,
                "after": m.after,
                "priority": m.priority,
            }
            for m in manifests
        ],
        "execution_plan": plan.to_dict(),
        "delivery_pipeline": delivery_pipeline,
    }


class CustomerLinkedinFromPromptRequest(BaseModel):
    message: str = Field(min_length=1)
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.get("/customer-linkedin/spec")
@log_call("customer_linkedin_spec")
async def customer_linkedin_spec() -> dict[str, Any]:
    return build_customer_linkedin_example()


@router.post("/customer-linkedin/from-prompt")
@log_call("customer_linkedin_from_prompt")
async def customer_linkedin_from_prompt(body: CustomerLinkedinFromPromptRequest) -> dict[str, Any]:
    msg = body.message.lower()
    if not ("linkedin" in msg and ("customer" in msg or "contact" in msg)):
        raise AppError("EXAMPLE_PROMPT_UNSUPPORTED")
    preview = build_customer_linkedin_example(user_overrides=body.user_overrides)
    return {
        "status": "preview_ready",
        "message": "Generated metadata, migration, UI diff, MCP diff, tests, and zero-downtime delivery plan for customer LinkedIn Profile URL.",
        "preview": preview,
    }
