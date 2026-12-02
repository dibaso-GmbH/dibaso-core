"""Generic omnibar HTTP surface — plan 120 P6."""

from __future__ import annotations

from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from .omnibar import OmnibarService

__all__ = ["build_omnibar_router"]


class OmnibarRequest(BaseModel):
    query: str


def build_omnibar_router(service: OmnibarService) -> APIRouter:
    router = APIRouter(
        prefix="/v1/ui", tags=["ui-omnibar"]
    )  # allowed-prefix-dup: disjoint endpoints under shared base

    @router.get("/omnibar/history")
    @log_call("omnibar_history")
    async def omnibar_history(
        limit: int = Query(default=50, ge=1, le=200),
        offset: int = Query(default=0, ge=0),
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict:
        return await service.history(ctx, limit=limit, offset=offset)

    @router.post("/omnibar/history/clear")
    @log_call("omnibar_history_clear")
    async def omnibar_history_clear(
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict:
        return {"cleared": await service.clear_history(ctx)}

    @router.post("/omnibar/resolve")
    @log_call("omnibar_resolve")
    async def omnibar_resolve(
        body: OmnibarRequest,
        ctx: SecurityContext = Depends(get_security_context),
    ) -> dict:
        return await service.resolve(ctx, body.query)

    return router
