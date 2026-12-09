"""Composition system-step handlers (plan 170 C1).

Thin async adapters that wrap the existing deterministic composition services
(admission, hermetic preview, artifact verification, lifecycle) as
``system_step`` handlers for the workflow engine. Each handler:

  * reads its inputs from the canonical task envelope's ``run_input`` (seeded at
    run start by the activation API),
  * calls the SAME service code path used elsewhere,
  * returns a JSON-serialisable dict consumed by gateway CEL, and
  * appends an immutable row to ``platform.extension_approval_event``.

Handlers live in the executor layer, NOT the deterministic zone. They do real
IO (DB, and — when binaries are present — OPA/cosign/syft). They MUST be
idempotent: the engine may retry, and event-key replay may re-invoke them.
Idempotency for the ledger is enforced with a ``NOT EXISTS`` guard on
``(activation_id, workflow_run_id, gate)``.

Registration is wired at job-worker startup via :func:`register_handlers`,
which is the only place that imports both ``dibaso_workflows`` and
``dibaso_composition``.
"""

from __future__ import annotations

import json
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_composition.activator import (
    ActivationStatus,
    build_plan,
    execute_activation,
)
from dibaso_composition.admission import ExtensionAdmissionInput, evaluate_admission
from dibaso_composition.admission.contract import (
    AdmissionContext,
    Approvals,
    ArtifactFacts,
    I18nFacts,
    McpFacts,
    ProvenanceFacts,
    SqlFacts,
    TestFacts,
)
from dibaso_composition.artifact import verify_capsule
from dibaso_composition.artifact.contract import CapsuleArtifact, Provenance
from dibaso_composition.lifecycle import ExtensionLifecycleState, is_transition_allowed

# Gate names recorded in the approval ledger.
GATE_STATIC_ADMISSION = "static_admission"
GATE_HERMETIC_PREVIEW = "hermetic_preview"
GATE_VERIFY_ARTIFACT = "verify_artifact"
GATE_STAGE = "stage"
GATE_PROMOTE = "promote"
GATE_QUARANTINE = "quarantine"


# ---------------------------------------------------------------------------
# Ledger helper (append-only, idempotent)
# ---------------------------------------------------------------------------


async def _record_event(
    pool: Any,
    ctx: SecurityContext,
    *,
    run_input: dict,
    gate: str,
    decision: str,
    reason: str | None = None,
    evidence_ref: str | None = None,
    data: dict | None = None,
) -> None:
    """Append one row to ``platform.extension_approval_event`` unless a row for
    this ``(activation_id, workflow_run_id, gate)`` already exists."""
    if pool is None:
        return
    activation_id = run_input.get("activation_id")
    if not activation_id:
        return
    workflow_run_id = run_input.get("workflow_run_id")
    tenant_id = run_input.get("tenant_id")
    capsule_digest = run_input.get("capsule_digest")
    actor = run_input.get("requested_by")
    sql = """
    INSERT INTO platform.extension_approval_event
        (activation_id, workflow_run_id, tenant_id, capsule_digest, decision,
         gate, actor_principal_id, reason, evidence_ref, data_json)
    SELECT $1, $2, $3, $4, $5, $6, $7, $8, $9, $10
    WHERE NOT EXISTS (
        SELECT 1 FROM platform.extension_approval_event
        WHERE activation_id = $1
          AND gate = $6
          AND workflow_run_id IS NOT DISTINCT FROM $2
    )
    """
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            sql,
            activation_id,
            workflow_run_id,
            tenant_id,
            capsule_digest,
            decision,
            gate,
            actor if _is_uuid(actor) else None,
            reason,
            evidence_ref,
            json.dumps(data or {}),
        )


def _is_uuid(value: Any) -> bool:
    import uuid as _uuid

    try:
        _uuid.UUID(str(value))
        return True
    except ValueError, TypeError, AttributeError:
        return False


async def _set_activation_status(
    pool: Any, ctx: SecurityContext, activation_id: str | None, status: str
) -> None:
    """Idempotently persist ``extension_activation.status``."""
    if pool is None or not activation_id:
        return
    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            "UPDATE platform.extension_activation SET status = $1 WHERE activation_id = $2::uuid",
            status,
            activation_id,
        )


# ---------------------------------------------------------------------------
# Input builders
# ---------------------------------------------------------------------------


def _build_admission_input(run_input: dict) -> ExtensionAdmissionInput:
    """Plan facts from ``admission_facts``; production, provenance and signature from the run."""
    facts = run_input.get("admission_facts") or {}
    capsule = run_input.get("capsule") or {}
    return ExtensionAdmissionInput(
        extension_id=str(facts.get("extension_id", "")),
        version=str(facts.get("version", "")),
        sql=SqlFacts(**facts.get("sql", {})),
        i18n=I18nFacts(**facts.get("i18n", {})),
        mcp=McpFacts(**facts.get("mcp", {})),
        artifacts=ArtifactFacts(**facts.get("artifacts", {})),
        tests=TestFacts(**facts.get("tests", {})),
        provenance=ProvenanceFacts(
            signed=bool(capsule.get("signature_b64")),
            has_sbom=bool(capsule.get("sbom_present")),
            has_provenance=bool(capsule.get("tar_path")),
        ),
        approvals=Approvals(**facts.get("approvals", {})),
        context=AdmissionContext(production=bool(run_input.get("production"))),
    )


def _build_capsule(descriptor: dict) -> CapsuleArtifact:
    """Build a :class:`CapsuleArtifact` from a run-input descriptor."""
    prov = descriptor.get("provenance", {})
    provenance = Provenance(
        source_ref=str(prov.get("source_ref", "")),
        builder_id=str(prov.get("builder_id", "")),
        build_params=dict(prov.get("build_params", {})),
        artifact_digest=str(prov.get("artifact_digest", descriptor.get("digest", ""))),
        dependencies=list(prov.get("dependencies", [])),
        test_evidence=dict(prov.get("test_evidence", {})),
        admission_verdict=str(
            prov.get("admission_verdict", descriptor.get("admission_verdict", "ALLOW"))
        ),
        slsa_level=int(prov.get("slsa_level", 2)),
    )
    return CapsuleArtifact(
        extension_id=str(descriptor.get("extension_id", "")),
        version=str(descriptor.get("version", "")),
        tar_path=str(descriptor.get("tar_path", "")),
        digest=str(descriptor.get("digest", "")),
        provenance=provenance,
        admission_verdict=str(descriptor.get("admission_verdict", "ALLOW")),
        sbom_present=bool(descriptor.get("sbom_present", False)),
        preview_evidence_present=bool(descriptor.get("preview_evidence_present", False)),
        signature_b64=descriptor.get("signature_b64"),
        signature_scheme=descriptor.get("signature_scheme"),
        signer_identity=descriptor.get("signer_identity"),
    )


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


@log_call("extension_static_admission")
async def static_admission(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Deterministic admission gate. Returns ``{verdict, denies, warns}``."""
    run_input = task_input.get("run_input") or {}
    decision = evaluate_admission(_build_admission_input(run_input))
    denies = [{"code": r.code, "message": r.message} for r in decision.denies]
    warns = [{"code": r.code, "message": r.message} for r in decision.warns]
    result = {"verdict": decision.verdict, "denies": denies, "warns": warns}
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_STATIC_ADMISSION,
        decision=decision.verdict,
        reason=("; ".join(r["code"] for r in denies) or None),
        data=result,
    )
    return result


@log_call("extension_verify_artifact")
async def verify_artifact(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Verify the signed capsule + provenance. Returns ``{verified, reasons,
    ...provenance facts}``.

    Production activations MUST present a signed capsule tarball — its absence
    is a hard failure. Non-production (dev / example-package) activations have
    no built capsule; they pass this gate with an ``unpackaged_dev_activation``
    warning so the remaining gates (admission, preview, human approval) still
    govern promotion. The signature requirement is never relaxed in production.
    """
    run_input = task_input.get("run_input") or {}
    descriptor = run_input.get("capsule") or {}
    production = bool(run_input.get("production", False))

    if not production and not descriptor.get("tar_path"):
        result = {
            "verified": True,
            "reasons": [],
            "warnings": ["unpackaged_dev_activation"],
            "capsule_digest": descriptor.get("digest"),
            "payload_digest": descriptor.get("digest"),
            "signer_identity": None,
            "builder_id": (descriptor.get("provenance") or {}).get("builder_id"),
            "source_ref": (descriptor.get("provenance") or {}).get("source_ref"),
            "resolved_dependency_digests": [],
        }
        await _record_event(
            pool,
            ctx,
            run_input=run_input,
            gate=GATE_VERIFY_ARTIFACT,
            decision="verified",
            reason="unpackaged_dev_activation",
            data=result,
        )
        return result

    capsule = _build_capsule(descriptor)
    vr = verify_capsule(capsule, production=production)
    result = {
        "verified": vr.ok,
        "reasons": list(vr.failures),
        "warnings": list(vr.warnings),
        "capsule_digest": capsule.digest,
        "payload_digest": capsule.provenance.artifact_digest,
        "signer_identity": capsule.signer_identity,
        "builder_id": capsule.provenance.builder_id,
        "source_ref": capsule.provenance.source_ref,
        "resolved_dependency_digests": list(capsule.provenance.dependencies),
    }
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_VERIFY_ARTIFACT,
        decision=("verified" if vr.ok else "rejected"),
        reason=("; ".join(vr.failures) or None),
        data=result,
    )
    return result


@log_call("extension_hermetic_preview")
async def hermetic_preview(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Hermetic preview gate. Returns ``{passed, evidence_ref, outcome}``.

    When the run already carries a precomputed preview outcome (the e2e harness
    or a prior attempt), it is reused idempotently. Otherwise this is reported
    as not-yet-run (``passed: false``) so the gateway routes to remediation —
    the full disposable-schema preview is driven by the activation harness.
    """
    run_input = task_input.get("run_input") or {}
    preview = run_input.get("preview") or {}
    passed = bool(preview.get("passed", False))
    evidence_ref = preview.get("evidence_ref")
    result = {
        "passed": passed,
        "evidence_ref": evidence_ref,
        "outcome": preview.get("outcome", ("PASS" if passed else "FAIL")),
    }
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_HERMETIC_PREVIEW,
        decision=("passed" if passed else "failed"),
        evidence_ref=evidence_ref,
        data=result,
    )
    return result


@log_call("extension_stage")
async def stage(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Move APPROVED → STAGED (canary checkpoint). Returns ``{state: 'STAGED'}``.

    No schema mutation happens here — staging is the pre-apply marker. The real
    DDL + snapshot publication is performed by :func:`promote`.
    """
    run_input = task_input.get("run_input") or {}
    if not is_transition_allowed(
        ExtensionLifecycleState.APPROVED, ExtensionLifecycleState.STAGED
    ):  # pragma: no cover - invariant
        raise RuntimeError("APPROVED->STAGED not allowed by lifecycle machine")
    await _set_activation_status(
        pool, ctx, run_input.get("activation_id"), ActivationStatus.STAGED.value
    )
    result = {"state": ExtensionLifecycleState.STAGED.value}
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_STAGE,
        decision=ExtensionLifecycleState.STAGED.value,
        data=result,
    )
    return result


@log_call("extension_promote")
async def promote(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Move STAGED → ACTIVE (broad). Performs the REAL activation: migrations,
    optional test suite, and snapshot publication via ``execute_activation``.
    Returns ``{state, execution}``."""
    run_input = task_input.get("run_input") or {}
    if not is_transition_allowed(
        ExtensionLifecycleState.STAGED, ExtensionLifecycleState.ACTIVE
    ):  # pragma: no cover - invariant
        raise RuntimeError("STAGED->ACTIVE not allowed by lifecycle machine")

    activation_id = run_input.get("activation_id")
    execution: dict | None = None
    if pool is not None and activation_id:
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT snapshot_id, bundle_id, bundle_version "
                "FROM platform.extension_activation WHERE activation_id = $1::uuid",
                activation_id,
            )
            if row is None:
                raise AppError(
                    "EXT_ACTIVATION_NOT_FOUND", meta={"activation_id": str(activation_id)}
                )
            plan = build_plan(row["bundle_id"], row["bundle_version"])
            execution = await execute_activation(
                conn,
                plan,
                {
                    "activation_id": str(activation_id),
                    "snapshot_id": str(row["snapshot_id"]),
                },
            )

    state = execution.get("status") if execution else ExtensionLifecycleState.ACTIVE.value
    result = {"state": state, "execution": execution}
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_PROMOTE,
        decision=state,
        data={"state": state},
    )
    return result


@log_call("extension_quarantine")
async def quarantine(*, task_input: dict, pool: Any, ctx: SecurityContext) -> dict:
    """Terminal compensation branch. Records QUARANTINED/DENIED, sets the
    activation status, and returns ``{state}``. ``DENIED`` is used when
    admission/verification rejected the capsule; ``QUARANTINED`` for a
    post-stage health/decision failure."""
    run_input = task_input.get("run_input") or {}
    state = str(run_input.get("quarantine_state") or ExtensionLifecycleState.QUARANTINED.value)
    reason = run_input.get("quarantine_reason")
    await _set_activation_status(pool, ctx, run_input.get("activation_id"), state)
    result = {"state": state}
    await _record_event(
        pool,
        ctx,
        run_input=run_input,
        gate=GATE_QUARANTINE,
        decision=state,
        reason=reason,
        data=result,
    )
    return result


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

_PURPOSE_HANDLERS = {
    "extension.static_admission": static_admission,
    "extension.hermetic_preview": hermetic_preview,
    "extension.verify_artifact": verify_artifact,
    "extension.stage": stage,
    "extension.promote": promote,
    "extension.quarantine": quarantine,
}


def register_handlers() -> None:
    """Register every extension approval system-step handler with the engine.

    Safe to call repeatedly (idempotent registration). Called at job-worker
    startup — the single seam that couples the engine to composition.
    """
    from dibaso_workflows.executors.system_step import register_system_step

    for purpose, handler in _PURPOSE_HANDLERS.items():
        register_system_step(purpose, handler, platform_only=True)


__all__ = [
    "static_admission",
    "hermetic_preview",
    "verify_artifact",
    "stage",
    "promote",
    "quarantine",
    "register_handlers",
    "GATE_STATIC_ADMISSION",
    "GATE_HERMETIC_PREVIEW",
    "GATE_VERIFY_ARTIFACT",
    "GATE_STAGE",
    "GATE_PROMOTE",
    "GATE_QUARANTINE",
]
