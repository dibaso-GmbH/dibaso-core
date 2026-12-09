from __future__ import annotations

import json
import logging
import os
import uuid
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.ownership.prefix_registry import is_framework_ui_key
from dibaso_examples.extension_pipeline import STANDARD_TEST_SUITE

from .admission import ExtensionAdmissionInput, evaluate_admission
from .admission.contract import (
    ArtifactFacts as AdmissionArtifactFacts,
)
from .admission.contract import I18nFacts as AdmissionI18nFacts
from .admission.contract import McpFacts as AdmissionMcpFacts
from .admission.contract import (
    SqlFacts as AdmissionSqlFacts,
)
from .admission.contract import (
    TestFacts as AdmissionTestFacts,
)
from .agent_web_tools import platform_egress_allowlist
from .conflict_detector import detect_conflicts
from .framework_objects import FRAMEWORK_OWNED_OBJECTS, is_schema_placement_allowed
from .merger import merge_effective_snapshot
from .migration_capsule import load_migration_capsules
from .migrator import execute_migration_plan
from .models import ActivationPlan, Conflict, ExtensionPackage
from .observability import (
    activation_span,
    log_activation_transition,
    migration_span,
    plan_creation_span,
    record_activation_attempt,
    record_activation_duration,
    record_activation_failure,
    record_suite_run_duration,
    snapshot_publish_span,
    suite_run_span,
)
from .ownership_ledger import OwnershipLedger
from .package_resolver import resolve_dependencies
from .planner import resolve_order
from .registry import (
    default_examples_dir,
    discover_bundles,
    discover_packages,
    find_bundle,
    find_package,
)
from .snapshot import publish_snapshot
from .sql_classifier import SqlClassifier
from .validator import validate_bundle, validate_package

logger = logging.getLogger(__name__)


class ActivationStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    READY_TO_APPLY = "READY_TO_APPLY"
    IN_APPROVAL = "IN_APPROVAL"
    APPLYING = "APPLYING"
    STAGED = "STAGED"
    ACTIVE = "ACTIVE"
    QUARANTINED = "QUARANTINED"
    DENIED = "DENIED"
    FAILED = "FAILED"


def build_plan(
    bundle_id: str, bundle_version: str | None = None, *, examples_dir: str | None = None
) -> ActivationPlan:
    with plan_creation_span(bundle_id):
        return _build_plan_impl(bundle_id, bundle_version, examples_dir=examples_dir)


def _build_plan_impl(
    bundle_id: str, bundle_version: str | None = None, *, examples_dir: str | None = None
) -> ActivationPlan:
    base = Path(examples_dir) if examples_dir else default_examples_dir()
    packages = discover_packages(base)
    bundles = discover_bundles(base)

    bundle = find_bundle(bundles, bundle_id, bundle_version)
    validation_issues = validate_bundle(bundle, packages)
    blocking_issues = [issue for issue in validation_issues if issue.severity == "ERROR"]
    if blocking_issues:
        raise AppError(
            "COMP_ACTIVATION_ERROR",
            meta={"detail": "; ".join(issue.message for issue in blocking_issues)},
        )

    selected: list[ExtensionPackage] = [
        find_package(packages, ref["extension_id"], ref.get("version")) for ref in bundle.extensions
    ]

    for pkg in selected:
        validation_issues.extend(validate_package(pkg))

    hard, soft = detect_conflicts(selected)
    order, order_conflicts = resolve_order(selected, bundle)
    hard.extend([c for c in validation_issues if c.severity == "ERROR"])
    soft.extend([c for c in validation_issues if c.severity == "WARNING"])
    hard.extend(order_conflicts)

    selected_ids = {pkg.extension_id for pkg in selected}
    ordered_pkgs = [
        next(pkg for pkg in selected if pkg.extension_id == eid)
        for eid in order
        if eid in selected_ids
    ]
    snapshot = merge_effective_snapshot(ordered_pkgs)

    # --- Phase B: package-model dependency resolution ---------------------
    # Resolve hard dependency edges (depends/pre_depends) against the full
    # discovered candidate set; missing hard deps become blocking conflicts,
    # and declared conflicts/breaks raise typed planner errors.
    resolution = resolve_dependencies(ordered_pkgs, list(packages.values()))
    for target in resolution.missing:
        hard.append(
            Conflict(
                severity="ERROR",
                code="EXT_DEP_MISSING",
                message=f"unresolved hard dependency: {target}",
                details={"target": target},
            )
        )

    # --- Phase B: parser-based migration classification + ownership -------
    # Replaces the legacy token-grep classifier. ``load_migration_capsules``
    # verifies each migration's checksum (EXT_MIGRATION_DRIFT on tamper) and
    # rejects mutation of framework-owned objects (EXT_MIGRATION_FORBIDDEN_REF).
    # An ownership ledger detects cross-extension migration-id and created-table
    # collisions deterministically at plan time.
    classifier = SqlClassifier()
    ledger = OwnershipLedger()
    framework_objects = set(FRAMEWORK_OWNED_OBJECTS)
    migration_items: list[dict[str, Any]] = []
    migration_classes: list[str] = []
    migration_sql: dict[str, str] = {}
    for pkg in ordered_pkgs:
        try:
            nodes = load_migration_capsules(
                pkg, framework_objects=framework_objects, classifier=classifier
            )
        except AppError as exc:
            hard.append(Conflict("ERROR", exc.code, exc.message, dict(exc.meta or {})))
            continue
        for node in nodes:
            sql_text = Path(node.path).read_text()
            rel = os.path.relpath(node.path, pkg.root_dir)
            migration_sql[f"{node.extension_id}/{rel}"] = sql_text
            try:
                ledger.record(
                    extension_id=node.extension_id,
                    extension_version=node.extension_version,
                    artifact_kind="migration",
                    artifact_key=node.id,
                    checksum=node.checksum,
                )
                # db-object ownership uses CREATEd tables only: field
                # extensions legitimately ALTER the shared extension table.
                for obj in classifier.created_objects(sql_text):
                    if not is_schema_placement_allowed(obj, extension_id=node.extension_id):
                        raise AppError(
                            "EXT_SCHEMA_ISOLATION",
                            meta={
                                "owner": f"{node.extension_id}@{node.extension_version}",
                                "object": obj,
                                "migration": node.id,
                            },
                        )
                    ledger.record(
                        extension_id=node.extension_id,
                        extension_version=node.extension_version,
                        artifact_kind="db_object",
                        artifact_key=obj,
                        checksum=node.checksum,
                    )
            except AppError as exc:
                hard.append(
                    Conflict(
                        severity="ERROR",
                        code=exc.code,
                        message=f"ownership collision for {node.extension_id}@{node.extension_version}",
                        details={"migration": node.id, **(exc.meta or {})},
                    )
                )
            migration_items.append(
                {
                    "extension_id": node.extension_id,
                    "extension_version": node.extension_version,
                    "file": rel,
                    "classification": node.classification,
                }
            )
            migration_classes.append(node.classification)

    additive_only = (
        all(cls == "ADDITIVE_SAFE" for cls in migration_classes) if migration_classes else True
    )

    # --- Phase F1: zero-in-process-execution enforcement ------------------
    # Extension capsules describe data + declarative artifacts only. Arbitrary
    # in-process Python is banned: any ``.py`` file inside a selected capsule
    # is a hard activation failure (compute must run out-of-process behind a
    # declared MCP endpoint, never imported into the platform). Vendored
    # third-party trees and bytecode caches are not capsule-authored code and
    # are excluded from the scan.
    _PY_SCAN_EXCLUDES = {".venv", "venv", "node_modules", "__pycache__", ".git", "dist", "build"}
    for pkg in ordered_pkgs:
        root = Path(pkg.root_dir)
        for py_file in root.rglob("*.py"):
            rel_parts = py_file.relative_to(root).parts
            if any(part in _PY_SCAN_EXCLUDES for part in rel_parts):
                continue
            hard.append(
                Conflict(
                    severity="ERROR",
                    code="EXT_INPROCESS_CODE_FORBIDDEN",
                    message=(
                        f"extension {pkg.extension_id}@{pkg.version} ships in-process "
                        f"Python ({'/'.join(rel_parts)}); compute must run behind a "
                        "declared MCP endpoint"
                    ),
                    details={
                        "owner": f"{pkg.extension_id}@{pkg.version}",
                        "file": "/".join(rel_parts),
                    },
                )
            )

    sensitive = any(bool(pkg.security.get("requires_hitl_for_activation")) for pkg in ordered_pkgs)
    auto_promote = additive_only and not hard and not sensitive

    extension_tests = []
    for pkg in ordered_pkgs:
        tests_ref = pkg.artifacts.get("tests")
        if tests_ref:
            p = Path(pkg.root_dir) / tests_ref
            try:
                payload = json.loads(p.read_text())
            except Exception:
                payload = {"source": tests_ref}
            extension_tests.append(
                {
                    "extension_id": pkg.extension_id,
                    "extension_version": pkg.version,
                    "payload": payload,
                }
            )

    selected_extension_refs = [
        {"extension_id": pkg.extension_id, "version": pkg.version} for pkg in ordered_pkgs
    ]

    # --- Phase G1: policy-as-code admission decision ----------------------
    # Project the plan-level facts onto the admission input contract and run
    # the REAL OPA policy (or its deterministic Python mirror). The verdict is
    # advisory at plan time; promotion APIs require verdict==ALLOW for the
    # exact artifact being promoted.
    admission_codes = {c.code for c in hard}
    admission_input = ExtensionAdmissionInput(
        extension_id=bundle.bundle_id,
        version=bundle.version,
        sql=AdmissionSqlFacts(
            has_destructive=any(cls in {"DESTRUCTIVE", "UNKNOWN"} for cls in migration_classes),
            has_backfill=any(
                cls in {"BACKFILL", "ADDITIVE_REQUIRES_BACKFILL"} for cls in migration_classes
            ),
            framework_object_mutations=[
                str((c.details or {}).get("object", ""))
                for c in hard
                if c.code == "EXT_MIGRATION_FORBIDDEN_REF" and (c.details or {}).get("object")
            ],
            out_of_schema_objects=[
                str((c.details or {}).get("object", ""))
                for c in hard
                if c.code == "EXT_SCHEMA_ISOLATION" and (c.details or {}).get("object")
            ],
        ),
        artifacts=AdmissionArtifactFacts(
            has_inprocess_python="EXT_INPROCESS_CODE_FORBIDDEN" in admission_codes
        ),
        tests=AdmissionTestFacts(
            count=len(extension_tests),
            e2e_count=sum(1 for pkg in ordered_pkgs if pkg.artifacts.get("e2e_scenarios")),
        ),
        i18n=AdmissionI18nFacts(namespace_collisions=_namespace_collisions(ordered_pkgs)),
        mcp=AdmissionMcpFacts(
            egress_hosts=sorted(
                {
                    host
                    for pkg in ordered_pkgs
                    for ep in pkg.mcp_endpoints
                    for host in [
                        *ep.get("egress_allowlist", []),
                        urlparse(ep.get("url", "")).hostname,
                    ]
                    if host
                }
            ),
            egress_allowlist=sorted(platform_egress_allowlist()),
        ),
    )
    admission_decision = evaluate_admission(admission_input)
    requires_hitl = (
        sensitive or bool(hard) or not additive_only or admission_decision.verdict != "ALLOW"
    )
    admission_payload = {
        "verdict": admission_decision.verdict,
        "denies": [{"code": r.code, "message": r.message} for r in admission_decision.denies],
        "warns": [{"code": r.code, "message": r.message} for r in admission_decision.warns],
    }

    return ActivationPlan(
        plan_id=str(uuid.uuid4()),
        bundle_id=bundle.bundle_id,
        bundle_version=bundle.version,
        selected_extensions=[pkg.extension_id for pkg in ordered_pkgs],
        selected_extension_refs=selected_extension_refs,
        resolved_order=order,
        hard_conflicts=hard,
        soft_collisions=soft,
        migration_plan={
            "items": migration_items,
            "zero_downtime_eligible": additive_only,
        },
        test_plan={
            "standard_suite": STANDARD_TEST_SUITE,
            "extension_tests": extension_tests,
            "all_tests_must_pass": True,
        },
        snapshot=snapshot,
        requires_hitl=requires_hitl,
        auto_promote_eligible=auto_promote and not requires_hitl,
        admission=admission_payload,
        admission_facts=admission_input.to_input_document(),
        migration_sql=migration_sql,
    )


def _namespace_collisions(packages: list[ExtensionPackage]) -> list[str]:
    owners: dict[str, str] = {}
    return sorted(
        {
            prefix
            for pkg in packages
            for prefix in (pkg.artifacts.get("i18n") or {}).get("namespace_prefixes", [])
            if is_framework_ui_key(prefix)
            or owners.setdefault(prefix, pkg.extension_id) != pkg.extension_id
        }
    )


async def _insert_test_runs(conn: asyncpg.Connection, plan: ActivationPlan) -> list[dict[str, Any]]:
    test_runs: list[dict[str, Any]] = []

    for test_case in plan.test_plan.get("standard_suite", []):
        test_run_id = str(uuid.uuid4())
        payload = {
            "kind": "standard_suite_case",
            "case": test_case,
            "status": "QUEUED",
        }
        await conn.execute(
            """
            INSERT INTO platform.extension_test_run(test_run_id, plan_id, suite_name, status, results_json)
            VALUES($1::uuid, $2::uuid, $3, 'QUEUED', $4::jsonb)
            """,
            test_run_id,
            plan.plan_id,
            str(test_case.get("name") or "framework_standard_suite"),
            json.dumps(payload),
        )
        test_runs.append(
            {"test_run_id": test_run_id, "suite_name": payload["case"]["name"], "status": "QUEUED"}
        )

    for extension_test in plan.test_plan.get("extension_tests", []):
        test_run_id = str(uuid.uuid4())
        suite_name = (
            f"extension:{extension_test['extension_id']}@{extension_test['extension_version']}"
        )
        payload = {
            "kind": "extension_suite",
            "suite": extension_test,
            "status": "QUEUED",
        }
        await conn.execute(
            """
            INSERT INTO platform.extension_test_run(test_run_id, plan_id, suite_name, status, results_json)
            VALUES($1::uuid, $2::uuid, $3, 'QUEUED', $4::jsonb)
            """,
            test_run_id,
            plan.plan_id,
            suite_name,
            json.dumps(payload),
        )
        test_runs.append({"test_run_id": test_run_id, "suite_name": suite_name, "status": "QUEUED"})

    return test_runs


@log_call("activate_bundle")
async def activate_bundle(
    conn: asyncpg.Connection,
    plan: ActivationPlan,
    tenant_id: str | None = None,
    activated_by: str | None = None,
) -> dict[str, Any]:
    async with conn.transaction():
        snapshot_id = str(uuid.uuid4())
        await conn.execute(
            """
            INSERT INTO platform.extension_plan(plan_id, bundle_id, bundle_version, resolved_order, conflicts_json, migration_plan_json, test_plan_json, effective_metadata_hash)
            VALUES($1::uuid,$2,$3,$4::jsonb,$5::jsonb,$6::jsonb,$7::jsonb,$8)
            """,
            plan.plan_id,
            plan.bundle_id,
            plan.bundle_version,
            json.dumps(plan.resolved_order),
            json.dumps(
                {
                    "hard_conflicts": [c.to_dict() for c in plan.hard_conflicts],
                    "soft_collisions": [c.to_dict() for c in plan.soft_collisions],
                }
            ),
            json.dumps(plan.migration_plan),
            json.dumps(plan.test_plan),
            plan.snapshot.hash,
        )
        await conn.execute(
            """
            INSERT INTO platform.extension_snapshot(snapshot_id, bundle_id, bundle_version, entity_snapshot_json, ui_snapshot_json, mcp_snapshot_json, security_snapshot_json, hash)
            VALUES($1::uuid,$2,$3,$4::jsonb,$5::jsonb,$6::jsonb,$7::jsonb,$8)
            """,
            snapshot_id,
            plan.bundle_id,
            plan.bundle_version,
            json.dumps(plan.snapshot.entity_patches),
            json.dumps(plan.snapshot.ui_diffs),
            json.dumps(plan.snapshot.mcp_diffs),
            json.dumps(plan.snapshot.security),
            plan.snapshot.hash,
        )
        test_runs = await _insert_test_runs(conn, plan)
        activation_id = str(uuid.uuid4())
        status = "PENDING_REVIEW" if plan.requires_hitl else "READY_TO_APPLY"
        await conn.execute(
            """
            INSERT INTO platform.extension_activation(activation_id, tenant_id, bundle_id, bundle_version, status, activated_by, plan_id, snapshot_id)
            VALUES($1::uuid,$2::uuid,$3,$4,$5,$6::uuid,$7::uuid,$8::uuid)
            """,
            activation_id,
            tenant_id,
            plan.bundle_id,
            plan.bundle_version,
            status,
            activated_by,
            plan.plan_id,
            snapshot_id,
        )

    return {
        "activation_id": activation_id,
        "status": status,
        "requires_hitl": plan.requires_hitl,
        "auto_promote_eligible": plan.auto_promote_eligible,
        "snapshot_id": snapshot_id,
        "activation_recorded": True,
        "applied_to_runtime": False,
        "migrations_executed": False,
        "tests_enqueued": len(test_runs),
        "test_runs": test_runs,
    }


async def update_activation_status(
    conn: asyncpg.Connection,
    activation_id: str,
    status: ActivationStatus,
) -> None:
    await conn.execute(
        """
        UPDATE platform.extension_activation
           SET status = $1
         WHERE activation_id = $2::uuid
        """,
        status.value,
        activation_id,
    )
    logger.info(
        "activation_state_transition",
        extra={"activation_id": activation_id, "status": status.value},
    )


@log_call("execute_activation")
async def execute_activation(
    conn: asyncpg.Connection,
    plan: ActivationPlan,
    activation_result: dict[str, Any],
    *,
    sql_loader: dict[str, str] | None = None,
    suite_runner: Any | None = None,
) -> dict[str, Any]:
    """Execute a full activation: migrations → test suite → snapshot publication.

    This is the Phase 2 activation runner.  It transitions the activation through
    APPLYING → ACTIVE (on success) or APPLYING → FAILED (on error).

    Args:
        conn: asyncpg connection (caller manages transaction boundaries).
        plan: The ActivationPlan built by ``build_plan``.
        activation_result: The dict returned by ``activate_bundle``.
        sql_loader: Optional mapping of migration file paths to SQL text.
        suite_runner: Optional callable ``(plan) -> SuiteResult`` for test
            execution.  When ``None``, tests are skipped (useful for
            environments without pytest/subprocess access).

    Returns:
        A summary dict with final status, migration result, test result,
        and snapshot publication status.

    Rollback / deactivation policy
    --------------------------------
    - If migrations fail, the activation is marked FAILED.  The caller should
      roll back the enclosing transaction so that partially applied DDL is
      reverted.
    - If tests fail, the activation is marked FAILED and no snapshot is
      published.  Already-applied migrations remain (they are additive-safe by
      design) but the snapshot is NOT promoted, so runtime consumers continue
      using the previous active snapshot.
    - Deactivation of a previously ACTIVE bundle should be done by publishing
      a new snapshot that excludes the bundle, or by setting the activation
      status to a future DEACTIVATED state (not yet implemented).
    """
    import time as _time

    activation_id = activation_result["activation_id"]
    snapshot_id = activation_result["snapshot_id"]
    _start = _time.monotonic()

    with activation_span(activation_id, plan.bundle_id):
        # Transition to APPLYING
        await update_activation_status(conn, activation_id, ActivationStatus.APPLYING)
        log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.APPLYING.value)
        record_activation_attempt(plan.bundle_id, ActivationStatus.APPLYING.value)

        # --- Step 1: Execute migrations ---
        migration_result: dict[str, Any] | None = None
        try:
            with migration_span(activation_id, plan.bundle_id):
                async with conn.transaction():
                    migration_result = await execute_migration_plan(
                        conn,
                        plan.migration_plan,
                        sql_loader=sql_loader,
                    )
                if not migration_result["success"]:
                    await update_activation_status(conn, activation_id, ActivationStatus.FAILED)
                    log_activation_transition(
                        activation_id, plan.bundle_id, ActivationStatus.FAILED.value
                    )
                    record_activation_failure(plan.bundle_id, "migration")
                    record_activation_duration(plan.bundle_id, _time.monotonic() - _start)
                    return {
                        "activation_id": activation_id,
                        "status": ActivationStatus.FAILED.value,
                        "migrations_executed": False,
                        "migration_result": migration_result,
                        "tests_passed": None,
                        "snapshot_published": False,
                        "applied_to_runtime": False,
                    }
        except Exception:
            logger.exception(
                "activation_migration_failed",
                extra={"activation_id": activation_id},
            )
            await update_activation_status(conn, activation_id, ActivationStatus.FAILED)
            log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.FAILED.value)
            record_activation_failure(plan.bundle_id, "migration_exception")
            record_activation_duration(plan.bundle_id, _time.monotonic() - _start)
            return {
                "activation_id": activation_id,
                "status": ActivationStatus.FAILED.value,
                "migrations_executed": False,
                "migration_result": None,
                "tests_passed": None,
                "snapshot_published": False,
                "applied_to_runtime": False,
            }

        # --- Step 2: Run test suite ---
        tests_passed: bool | None = None
        test_result: Any = None
        if suite_runner is not None:
            with suite_run_span(activation_id, plan.bundle_id):
                _suite_start = _time.monotonic()
                try:
                    test_result = suite_runner(plan)
                    tests_passed = bool(getattr(test_result, "passed", test_result))
                except Exception:
                    logger.exception(
                        "activation_suite_run_failed",
                        extra={"activation_id": activation_id},
                    )
                    tests_passed = False
                record_suite_run_duration(plan.bundle_id, _time.monotonic() - _suite_start)

            if not tests_passed:
                await update_activation_status(conn, activation_id, ActivationStatus.FAILED)
                log_activation_transition(
                    activation_id, plan.bundle_id, ActivationStatus.FAILED.value
                )
                record_activation_failure(plan.bundle_id, "suite_run")
                record_activation_duration(plan.bundle_id, _time.monotonic() - _start)
                return {
                    "activation_id": activation_id,
                    "status": ActivationStatus.FAILED.value,
                    "migrations_executed": True,
                    "migration_result": migration_result,
                    "tests_passed": False,
                    "test_result": getattr(test_result, "to_dict", lambda: None)(),
                    "snapshot_published": False,
                    "applied_to_runtime": False,
                }

        # --- Step 3: Publish snapshot ---
        try:
            with snapshot_publish_span(activation_id, plan.bundle_id, snapshot_id):
                async with conn.transaction():
                    snapshot_pub = await publish_snapshot(
                        conn,
                        snapshot_id,
                        plan.bundle_id,
                        plan.bundle_version,
                        activation_id=activation_id,
                    )
        except Exception:
            logger.exception(
                "activation_snapshot_publish_failed",
                extra={"activation_id": activation_id},
            )
            await update_activation_status(conn, activation_id, ActivationStatus.FAILED)
            log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.FAILED.value)
            record_activation_failure(plan.bundle_id, "snapshot_publish")
            record_activation_duration(plan.bundle_id, _time.monotonic() - _start)
            return {
                "activation_id": activation_id,
                "status": ActivationStatus.FAILED.value,
                "migrations_executed": True,
                "migration_result": migration_result,
                "tests_passed": tests_passed,
                "snapshot_published": False,
                "applied_to_runtime": False,
            }

        # --- Success: mark ACTIVE ---
        await update_activation_status(conn, activation_id, ActivationStatus.ACTIVE)
        log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.ACTIVE.value)
        record_activation_attempt(plan.bundle_id, ActivationStatus.ACTIVE.value)
        record_activation_duration(plan.bundle_id, _time.monotonic() - _start)

        # --- Step 4: Recompile query catalog for the new snapshot ---
        if os.environ.get("DIBASO_AUTO_COMPILE_CATALOG", "").lower() in ("1", "true", "yes"):
            try:
                from dibaso_common.db.sqlalchemy_core import metadata as _fw_meta
                from dibaso_examples.sqlalchemy_models import metadata as _ex_meta
                from dibaso_query_introspection.compile_catalog import compile_catalog as _cc

                await _cc(
                    conn,
                    framework_metadata=_fw_meta,
                    example_metadata=_ex_meta,
                    snapshot_id=snapshot_id,
                )
                logger.info(
                    "catalog_recompiled_after_activation",
                    extra={"snapshot_id": snapshot_id, "bundle_id": plan.bundle_id},
                )
            except Exception:
                logger.warning(
                    "catalog_recompile_failed_after_activation",
                    exc_info=True,
                    extra={"snapshot_id": snapshot_id},
                )

        return {
            "activation_id": activation_id,
            "status": ActivationStatus.ACTIVE.value,
            "migrations_executed": True,
            "migration_result": migration_result,
            "tests_passed": tests_passed,
            "snapshot_published": True,
            "snapshot_result": snapshot_pub,
            "applied_to_runtime": True,
        }
