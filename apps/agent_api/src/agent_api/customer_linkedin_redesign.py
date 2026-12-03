from __future__ import annotations

from dibaso_common.observability import log_call
from dibaso_examples.customer_linkedin_extension import build_customer_linkedin_example
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/examples/extensions", tags=["examples", "extensions", "chat"]
)  # allowed-prefix-dup: disjoint endpoints under shared base


class RedesignPromptRequest(BaseModel):
    message: str = Field(min_length=1)
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.post("/customer-linkedin/from-prompt")
@log_call("redesign_customer_linkedin_from_prompt")
async def redesign_customer_linkedin_from_prompt(body: RedesignPromptRequest) -> dict:
    message_l = body.message.lower()
    if not ("linkedin" in message_l and ("customer" in message_l or "contact" in message_l)):
        return {
            "status": "unsupported_example_prompt",
            "message": "This public example only supports prompts about adding a LinkedIn Profile URL field to customers.",
        }

    preview = build_customer_linkedin_example(user_overrides=body.user_overrides)
    return {
        "status": "preview_ready",
        "message": "Preview generated. Review metadata patches, migration SQL, UI diff, MCP tool diff, execution order, and zero-downtime delivery plan before promotion.",
        "preview": preview,
    }
