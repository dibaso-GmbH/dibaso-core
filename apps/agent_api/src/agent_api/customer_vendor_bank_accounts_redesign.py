from __future__ import annotations

from dibaso_common.observability import log_call
from dibaso_examples.customer_vendor_bank_accounts_extension import (
    build_customer_vendor_bank_accounts_example,
)
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/v1/examples/extensions", tags=["examples", "extensions", "agent"]
)  # allowed-prefix-dup: disjoint endpoints under shared base


class PromptRequest(BaseModel):
    message: str = Field(min_length=5, max_length=4000)


@router.post("/customer-vendor-bank-accounts/from-prompt")
@log_call("customer_vendor_bank_accounts_from_prompt")
async def customer_vendor_bank_accounts_from_prompt(body: PromptRequest) -> dict:
    preview = build_customer_vendor_bank_accounts_example()
    return {
        "status": "preview_ready",
        "prompt": body.message,
        "preview": preview,
    }
