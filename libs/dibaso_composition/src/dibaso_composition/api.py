from __future__ import annotations
from dibaso_common.observability import log_call

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from dibaso_common.errors import AppError
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context, require_any_role
from dibaso_common.security.security_context import SecurityContext

from .activator import activate_bundle, build_plan, execute_activation
from .registry import discover_bundles, discover_packages, find_bundle

router = APIRouter(prefix="/v1/extensions", tags=["extensions"])

_pool: asyncpg.Pool | None = None

COMPOSITION_ACTIVATION_DEP = require_any_role("platform_admin", "tenant_admin", "extension_admin")


def set_pool(pool: asyncpg.Pool) -> None:
    global _pool
    _pool = pool


class PlanRequest(BaseModel):
    bundle_id: str
    bundle_version: str | None = None


class ActivateRequest(BaseModel):
    bundle_id: str
    bundle_version: str | None = None
    tenant_id: str | None = None
    activated_by: str | None = None


@router.get("/packages")
@log_call("list_packages")
async def list_packages(_ctx: SecurityContext = Depends(get_security_context)) -> dict:
    pkgs = discover_packages()
    ordered = sorted(pkgs.values(), key=lambda pkg: (pkg.extension_id, pkg.version))
    return {
        "packages": [
            {
                "extension_id": pkg.extension_id,
                "version": pkg.version,
                "kind": pkg.kind,
                "description": pkg.description,
                "security": pkg.security,
            }
            for pkg in ordered
        ]
    }


@router.get("/bundles")
@log_call("list_bundles")
async def list_bundles(_ctx: SecurityContext = Depends(get_security_context)) -> dict:
    bundles = discover_bundles()
    ordered = sorted(bundles.values(), key=lambda bundle: (bundle.bundle_id, bundle.version))
    return {
        "bundles": [
            {
                "bundle_id": bundle.bundle_id,
                "version": bundle.version,
                "description": bundle.description,
                "extensions": bundle.extensions,
            }
            for bundle in ordered
        ]
    }


@router.get("/bundles/{bundle_id}")
@log_call("get_bundle")
async def get_bundle(
    bundle_id: str,
    version: str | None = Query(default=None),
    _ctx: SecurityContext = Depends(get_security_context),
) -> dict:
    bundles = discover_bundles()
    try:
        bundle = find_bundle(bundles, bundle_id, version)
    except KeyError:
        raise AppError("COMP_UNKNOWN_BUNDLE")
    return {
        "bundle_id": bundle.bundle_id,
        "version": bundle.version,
        "description": bundle.description,
        "extensions": bundle.extensions,
        "ordering_overrides": bundle.ordering_overrides,
        "activation_policy": bundle.activation_policy,
    }


@router.post("/plan")
@log_call("plan_bundle")
async def plan_bundle(body: PlanRequest, _ctx: SecurityContext = Depends(get_security_context)) -> dict:
    try:
        plan = build_plan(body.bundle_id, body.bundle_version)
    except KeyError:
        raise AppError("COMP_UNKNOWN_BUNDLE")
    except (ValueError, AppError) as e:
        raise AppError("COMP_BUNDLE_ERROR", meta={"detail": str(e)}) from e
    return plan.to_dict()


@router.post("/activate")
@log_call("activate")
async def activate(
    body: ActivateRequest,
    ctx: SecurityContext = Depends(COMPOSITION_ACTIVATION_DEP),
) -> dict:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    try:
        plan = build_plan(body.bundle_id, body.bundle_version)
    except KeyError:
        raise AppError("COMP_UNKNOWN_BUNDLE")
    except (ValueError, AppError) as e:
        raise AppError("COMP_BUNDLE_ERROR", meta={"detail": str(e)}) from e

    tenant_id = body.tenant_id or (str(ctx.tenant_id) if ctx.tenant_id else None)
    activated_by = body.activated_by or (str(ctx.principal_id) if ctx.principal_id else None)

    async with _pool.acquire() as conn:
        result = await activate_bundle(conn, plan, tenant_id=tenant_id, activated_by=activated_by)

        # If auto-promote eligible and no HITL required, execute activation immediately
        if plan.auto_promote_eligible and not plan.requires_hitl:
            execution = await execute_activation(conn, plan, result)
        else:
            execution = None

    return {
        "plan": plan.to_dict(),
        "activation": result,
        "execution": execution,
    }
