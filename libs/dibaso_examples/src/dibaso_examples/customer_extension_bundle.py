from __future__ import annotations

from copy import deepcopy
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from .customer_linkedin_extension import CHANGE_REQUEST as LINKEDIN_CHANGE_REQUEST
from .customer_linkedin_extension import _customer_linkedin_manifest
from .customer_notes_extension import CHANGE_REQUEST as NOTES_CHANGE_REQUEST
from .customer_notes_extension import _customer_notes_manifest
from .extension_pipeline import build_zero_downtime_delivery_pipeline
from .extensions_model import build_execution_plan

router = APIRouter(
    prefix="/v1/examples/extensions",
    tags=["examples", "extensions", "bundle"],
    dependencies=[Depends(get_security_context)],
)  # allowed-prefix-dup: disjoint endpoints under shared base


def build_customer_bundle_example(
    user_overrides: list[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    manifests = [_customer_notes_manifest(), _customer_linkedin_manifest()]
    plan = build_execution_plan(manifests, user_overrides=user_overrides)
    migration_files = [
        "apps/core_api/alembic/versions/20260226_0001_add_notes_to_customer_profile_ext.py",
        "apps/core_api/alembic/versions/20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.py",
    ]
    delivery_pipeline = build_zero_downtime_delivery_pipeline(
        extension_id="customer-bundle",
        sql_migration_file=", ".join(migration_files),
        sql_text="ALTER TABLE mdm.customer_profile_ext ADD COLUMN IF NOT EXISTS notes text NULL;\nALTER TABLE mdm.customer_profile_ext ADD COLUMN IF NOT EXISTS linkedin_profile_url text NULL;\n",
        generated_tests=[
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
        execution_plan=plan.to_dict(),
    )
    return {
        "change_requests": [
            deepcopy(NOTES_CHANGE_REQUEST),
            deepcopy(LINKEDIN_CHANGE_REQUEST),
        ],
        "extension_order": plan.extension_order,
        "execution_plan": plan.to_dict(),
        "delivery_pipeline": delivery_pipeline,
        "summary": {
            "message": "Both customer extensions concur safely. They target different field keys and UI sections, so they can be previewed, tested, and promoted together with virtually zero downtime.",
            "zero_downtime_eligible": delivery_pipeline["migration"]["zero_downtime_eligible"],
        },
    }


@router.get("/customer-bundle/spec")
@log_call("customer_bundle_spec")
async def customer_bundle_spec() -> dict[str, Any]:
    return build_customer_bundle_example()


class BundlePromptRequest(BaseModel):
    messages: list[str] = Field(min_length=2)
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.post("/customer-bundle/from-prompts")
@log_call("customer_bundle_from_prompts")
async def customer_bundle_from_prompts(body: BundlePromptRequest) -> dict[str, Any]:
    prompts = " ".join(body.messages).lower()
    if not ("notes" in prompts and "linkedin" in prompts and "customer" in prompts):
        raise AppError("EXAMPLE_PROMPT_UNSUPPORTED")
    return {
        "status": "preview_ready",
        "message": "Bundle preview generated. Both extensions concur and are zero-downtime eligible after standard-suite validation.",
        "preview": build_customer_bundle_example(user_overrides=body.user_overrides),
    }
