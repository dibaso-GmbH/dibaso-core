"""Session routes: the caller's principal, tenancy, roles, scopes and feature flags."""

from dibaso_common.observability import log_call
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/v1/session", tags=["session"])


@router.get("")
@log_call("get_session")
async def get_session(ctx: SecurityContext = Depends(get_security_context)) -> dict:
    return {
        "principal": {
            "principalId": str(ctx.principal_id) if ctx.principal_id else None,
            "principalType": ctx.principal_type,
            "displayName": None,
        },
        "tenancy": {
            "tenantId": str(ctx.tenant_id) if ctx.tenant_id else None,
            "tenantGroupId": str(ctx.tenant_group_id) if ctx.tenant_group_id else None,
            "tenantIds": [str(tenant_id) for tenant_id in ctx.tenant_ids],
        },
        "roles": sorted(ctx.roles),
        "scopes": sorted(ctx.scopes),
        "features": {
            "chatEnabled": True,
            "reportsEnabled": True,
            "knowledgeEnabled": True,
        },
    }


@router.get("/claims")
@log_call("get_session_claims")
async def get_session_claims(ctx: SecurityContext = Depends(get_security_context)) -> dict:
    return {
        "principalId": str(ctx.principal_id) if ctx.principal_id else None,
        "principalType": ctx.principal_type,
        "tenantId": str(ctx.tenant_id) if ctx.tenant_id else None,
        "tenantGroupId": str(ctx.tenant_group_id) if ctx.tenant_group_id else None,
        "tenantIds": [str(tenant_id) for tenant_id in ctx.tenant_ids],
        "roles": sorted(ctx.roles),
        "scopes": sorted(ctx.scopes),
    }
