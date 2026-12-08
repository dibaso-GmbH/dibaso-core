from __future__ import annotations

from copy import deepcopy
from pathlib import Path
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


EXAMPLES_ROOT = Path(__file__).resolve().parents[4] / "examples" / "customer_notes_extension"


CHANGE_REQUEST = {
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
    "list_behavior": {
        "show_in_default_list": False,
        "filterable": False,
        "sortable": False,
    },
    "search_behavior": {
        "full_text_search": False,
        "knowledge_plane_indexing": False,
    },
    "tests_required": [
        "schema_roundtrip",
        "api_roundtrip",
        "ui_render",
        "portal_hidden",
        "migration_additive",
    ],
}

METADATA_PATCHES = [
    {
        "file": "metadata/0001_entity_field.customer.notes.json",
        "content": {
            "entity_key": "customer",
            "field_key": "notes",
            "label": "Notes",
            "storage_class": "stable_companion",
            "physical_table": "mdm.customer_profile_ext",
            "physical_column": "notes",
            "data_type": "text",
            "nullable": True,
            "widget": "textarea",
            "max_length": 2000,
            "default_projection": False,
            "portal_visibility": {
                "customer": False,
                "vendor": False,
            },
        },
    },
    {
        "file": "metadata/0002_ui_patch.customer_detail.notes.json",
        "content": {
            "form_key": "customer_detail",
            "section_key": "delivery_logistics",
            "insert_mode": "after",
            "anchor_control": "delivery_instructions",
            "control_key": "notes",
            "label": "Notes",
            "widget": "textarea",
            "rows": 4,
        },
    },
    {
        "file": "metadata/0003_security.customer.notes.json",
        "content": {
            "entity_key": "customer",
            "field_key": "notes",
            "visible_to_internal": True,
            "editable_by_internal": True,
            "visible_to_customer_portal": False,
            "visible_to_vendor_portal": False,
            "visible_to_group_reports": False,
        },
    },
    {
        "file": "metadata/0004_tests.customer.notes.json",
        "content": {
            "generated_tests": [
                "schema_roundtrip",
                "api_roundtrip",
                "ui_render",
                "portal_hidden",
                "migration_additive",
            ]
        },
    },
]

SQL_MIGRATION = {
    "file": "sql/20260226_0001_add_notes_to_customer_profile_ext.sql",
    "content": "ALTER TABLE mdm.customer_profile_ext\nADD COLUMN IF NOT EXISTS notes text NULL;\n",
}

UI_SCHEMA_DIFF = {
    "file": "ui/customer_detail.ui.diff.json",
    "content": {
        "form": "customer_detail",
        "patch": {
            "section": "delivery_logistics",
            "insert_after": "delivery_instructions",
            "field": {
                "key": "notes",
                "label": "Notes",
                "widget": "textarea",
                "rows": 4,
                "placeholder": "Internal note for customer handling...",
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
                    "name": "notes",
                    "type": "string",
                    "required": False,
                    "maxLength": 2000,
                    "description": "Internal logistics note. Hidden from partner portals.",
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
                    "name": "notes",
                    "type": "string",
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
        "description": "Internal users can update and read notes through the customer API.",
    },
    {
        "name": "ui_render",
        "description": "Customer detail UI renders Notes under Delivery / Logistics after delivery_instructions.",
    },
    {
        "name": "portal_hidden",
        "description": "Customer and vendor portal responses must not include notes.",
    },
    {
        "name": "migration_additive",
        "description": "Migration is additive and introduces no destructive changes.",
    },
]


def _customer_notes_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="customer-notes",
        version="1.0.0",
        description="Adds an internal-only customer notes field in the customer logistics section.",
        priority=100,
        patches=[
            ExtensionPatch(
                patch_id="customer-notes.field.notes",
                extension_id="customer-notes",
                kind="field",
                target={"entity_key": "customer", "field_key": "notes"},
                payload={
                    "data_type": "text",
                    "storage_target": "mdm.customer_profile_ext",
                    "nullable": True,
                },
            ),
            ExtensionPatch(
                patch_id="customer-notes.ui.notes",
                extension_id="customer-notes",
                kind="ui",
                target={"form_key": "customer_detail", "section_key": "delivery_logistics"},
                payload={
                    "control_key": "notes",
                    "label": "Notes",
                    "anchor_control": "delivery_instructions",
                    "insert_mode": "after",
                },
                order_hint=20,
            ),
            ExtensionPatch(
                patch_id="customer-notes.tool.update_customer",
                extension_id="customer-notes",
                kind="tool",
                target={"tool_name": "update_customer", "field_key": "notes"},
                payload={"type": "string", "required": False},
            ),
        ],
    )


def _customer_logistics_banner_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="customer-logistics-banner",
        version="1.0.0",
        description="Adds a logistics factbox/banner to the same section without overwriting the notes field.",
        after=["customer-notes"],
        priority=120,
        patches=[
            ExtensionPatch(
                patch_id="customer-logistics-banner.ui.banner",
                extension_id="customer-logistics-banner",
                kind="ui",
                target={"form_key": "customer_detail", "section_key": "delivery_logistics"},
                payload={
                    "control_key": "shipping_ramp_hint",
                    "label": "Shipping Ramp Hint",
                    "anchor_control": "delivery_instructions",
                    "insert_mode": "after",
                },
                order_hint=30,
            ),
        ],
    )


def _customer_notes_conflict_manifest() -> ExtensionManifest:
    return ExtensionManifest(
        extension_id="customer-notes-richtext-conflict",
        version="1.0.0",
        description="Intentionally conflicting extension for documentation and tests.",
        priority=110,
        patches=[
            ExtensionPatch(
                patch_id="customer-notes-richtext-conflict.field.notes",
                extension_id="customer-notes-richtext-conflict",
                kind="field",
                target={"entity_key": "customer", "field_key": "notes"},
                payload={
                    "data_type": "richtext",
                    "storage_target": "mdm.customer_profile_ext",
                    "nullable": True,
                },
            )
        ],
    )


def build_customer_notes_example(
    user_overrides: list[tuple[str, str]] | None = None, include_conflict_example: bool = False
) -> dict[str, Any]:
    manifests = [_customer_notes_manifest(), _customer_logistics_banner_manifest()]
    if include_conflict_example:
        manifests.append(_customer_notes_conflict_manifest())
    plan = build_execution_plan(manifests, user_overrides=user_overrides)
    delivery_pipeline = build_zero_downtime_delivery_pipeline(
        extension_id="customer-notes",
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
        "delivery_pipeline": delivery_pipeline,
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
    }


class CustomerNotesFromPromptRequest(BaseModel):
    message: str = Field(min_length=1)
    include_conflict_example: bool = False
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.get("/customer-notes/spec")
@log_call("customer_notes_spec")
async def customer_notes_spec() -> dict[str, Any]:
    return build_customer_notes_example()


@router.post("/customer-notes/from-prompt")
@log_call("customer_notes_from_prompt")
async def customer_notes_from_prompt(body: CustomerNotesFromPromptRequest) -> dict[str, Any]:
    # This public example intentionally only supports one well-defined redesign request.
    msg = body.message.lower()
    if not ("customer" in msg and "notes" in msg):
        raise AppError("EXAMPLE_PROMPT_UNSUPPORTED")
    preview = build_customer_notes_example(
        user_overrides=body.user_overrides,
        include_conflict_example=body.include_conflict_example,
    )
    return {
        "status": "preview_ready",
        "message": "Generated metadata, migration, UI diff, MCP diff, and execution plan for customer notes.",
        "preview": preview,
    }
