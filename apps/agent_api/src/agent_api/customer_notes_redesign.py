from __future__ import annotations

from dibaso_common.observability import log_call
from dibaso_examples.customer_notes_extension import build_customer_notes_example
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/examples/extensions", tags=["examples", "extensions", "chat"]
)  # allowed-prefix-dup: disjoint endpoints under shared base


class RedesignPromptRequest(BaseModel):
    message: str = Field(min_length=1)
    include_conflict_example: bool = False
    user_overrides: list[tuple[str, str]] = Field(default_factory=list)


@router.post("/customer-notes/from-prompt")
@log_call("redesign_customer_notes_from_prompt")
async def redesign_customer_notes_from_prompt(body: RedesignPromptRequest) -> dict:
    message_l = body.message.lower()
    if not ("customer" in message_l and "notes" in message_l):
        return {
            "status": "unsupported_example_prompt",
            "message": "This public example only supports prompts about adding an internal 'notes' field to customers.",
        }

    preview = build_customer_notes_example(
        user_overrides=body.user_overrides,
        include_conflict_example=body.include_conflict_example,
    )
    return {
        "status": "preview_ready",
        "message": "Preview generated. Review metadata patches, migration SQL, UI diff, MCP tool diff, and tests before promotion.",
        "preview": preview,
    }
