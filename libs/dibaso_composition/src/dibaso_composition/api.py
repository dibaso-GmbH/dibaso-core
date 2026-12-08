from __future__ import annotations

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context, require_any_role
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows.launcher import start_workflow_run
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from .activator import activate_bundle, build_plan
from .registry import discover_bundles, discover_packages, find_bundle
from .workflow_definitions import seed_core_workflow_definitions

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
        raise AppError("COMP_UNKNOWN_BUNDLE") from None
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
async def plan_bundle(
    body: PlanRequest, _ctx: SecurityContext = Depends(get_security_context)
) -> dict:
    try:
        plan = build_plan(body.bundle_id, body.bundle_version)
    except KeyError:
        raise AppError("COMP_UNKNOWN_BUNDLE") from None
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
        raise AppError("COMP_UNKNOWN_BUNDLE") from None
    except (ValueError, AppError) as e:
        raise AppError("COMP_BUNDLE_ERROR", meta={"detail": str(e)}) from e

    tenant_id = body.tenant_id or (str(ctx.tenant_id) if ctx.tenant_id else None)
    activated_by = body.activated_by or (str(ctx.principal_id) if ctx.principal_id else None)

    async with rls_connection(_pool, ctx) as conn:
        activation = await activate_bundle(
            conn, plan, tenant_id=tenant_id, activated_by=activated_by
        )

    activation_id = activation["activation_id"]

    # Decision: EVERY activation flows through the SAME extension-approval
    # workflow — no inline fast lane. HITL activations pause at the human
    # approval node; non-HITL activations seed ``auto_approve`` so the worker
    # satisfies that node with a SYSTEM decision. All deterministic gates,
    # staging and promotion run as workflow system_steps for one uniform,
    # fully audited code path.
    requires_hitl = bool(plan.requires_hitl)
    run_input: dict = {
        "activation_id": activation_id,
        "bundle_id": plan.bundle_id,
        "bundle_version": plan.bundle_version,
        "plan_id": plan.plan_id,
        "capsule_digest": plan.snapshot.hash,
        "tenant_id": tenant_id,
        "requested_by": activated_by or "system",
        "require_distinct_approver": requires_hitl,
        "auto_approve": not requires_hitl,
        "admission_facts": plan.admission_facts or {},
        "capsule": {
            "extension_id": plan.bundle_id,
            "version": plan.bundle_version,
            "digest": plan.snapshot.hash,
            "admission_verdict": (plan.admission or {}).get("verdict", "ALLOW"),
            "provenance": {
                "source_ref": f"bundle:{plan.bundle_id}@{plan.bundle_version}",
                "builder_id": "dibaso-composition",
                "artifact_digest": plan.snapshot.hash,
                "admission_verdict": (plan.admission or {}).get("verdict", "ALLOW"),
            },
        },
        "production": False,
        "preview": {
            "passed": not plan.hard_conflicts,
            "evidence_ref": f"plan:{plan.plan_id}",
            "outcome": "PASS" if not plan.hard_conflicts else "FAIL",
        },
        "quarantine_state": "DENIED",
    }

    try:
        # Ensure the CORE approval workflow is registered for this tenant
        # (idempotent lazy seed), then start the run.
        await seed_core_workflow_definitions(_pool, ctx)
        started = await start_workflow_run(
            _pool,
            ctx,
            slug="extension-approval",
            input_json=run_input,
            trigger_kind="API",
            idempotency_key=str(activation_id),
            primary_resource_urn=f"urn:dibaso:extension-activation:{activation_id}",
            created_by=activated_by,
        )
    except AppError:
        raise
    except Exception as e:  # pragma: no cover - defensive
        raise AppError(
            "EXT_APPROVAL_RUN_START_FAILED",
            meta={"activation_id": str(activation_id), "detail": str(e)},
        ) from e

    # Link the run to the activation and move it into approval.
    async with rls_connection(_pool, ctx) as conn:
        await conn.execute(
            """
            UPDATE platform.extension_activation
               SET workflow_run_id = $1, status = 'IN_APPROVAL'
             WHERE activation_id = $2::uuid
            """,
            started.run_id,
            activation_id,
        )
        # Surface the run id to downstream gate handlers via run input so each
        # approval-ledger row links back to the run (root task already created).
        await conn.execute(
            """
            UPDATE workflow.biz_workflow_run
               SET input_json = jsonb_set(
                   COALESCE(input_json, '{}'::jsonb),
                   '{workflow_run_id}', to_jsonb($1::text), true)
             WHERE run_id = $1
            """,
            started.run_id,
        )

    activation["status"] = "IN_APPROVAL"
    activation["workflow_run_id"] = str(started.run_id)

    return {
        "plan": plan.to_dict(),
        "activation": activation,
        "workflow": {
            "run_id": str(started.run_id),
            "slug": started.slug,
            "version": started.version,
            "status": started.status,
            "requires_hitl": requires_hitl,
        },
    }
