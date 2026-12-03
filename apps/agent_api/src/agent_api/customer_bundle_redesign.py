from __future__ import annotations

from dibaso_common.observability import log_call
from dibaso_examples.customer_extension_bundle import build_customer_bundle_example
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/examples/extensions", tags=["examples", "extensions", "chat", "bundle"]
)  # allowed-prefix-dup: disjoint endpoints under shared base


class BundlePromptRequest(BaseModel):
    messages: list[str] = Field(min_length=2)
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.post("/customer-bundle/from-prompts")
@log_call("redesign_customer_bundle_from_prompts")
async def redesign_customer_bundle_from_prompts(body: BundlePromptRequest) -> dict:
    prompts = " ".join(body.messages).lower()
    if not ("notes" in prompts and "linkedin" in prompts and "customer" in prompts):
        return {
            "status": "unsupported_example_prompt",
            "message": "This public bundle example expects prompts for both customer notes and customer LinkedIn Profile URL.",
        }

    preview = build_customer_bundle_example(user_overrides=body.user_overrides)
    return {
        "status": "preview_ready",
        "message": "Bundle preview generated. Both extensions concur and are zero-downtime eligible after standard-suite validation.",
        "preview": preview,
    }
