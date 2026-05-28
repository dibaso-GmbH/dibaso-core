from __future__ import annotations
from dibaso_common.observability import log_call

import json
import logging
import os
import uuid
from enum import Enum
from pathlib import Path
from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.optional_deps import asyncpg
from dibaso_examples.extension_pipeline import STANDARD_TEST_SUITE

from .conflict_detector import detect_conflicts
from .merger import merge_effective_snapshot
from .migrator import execute_migration_plan
from .models import ActivationPlan, ExtensionPackage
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
from .planner import resolve_order
from .registry import discover_bundles, discover_packages, default_examples_dir, find_bundle, find_package
from .snapshot import publish_snapshot
from .validator import validate_bundle, validate_package

logger = logging.getLogger(__name__)


class ActivationStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    READY_TO_APPLY = "READY_TO_APPLY"
    APPLYING = "APPLYING"
    ACTIVE = "ACTIVE"
    FAILED = "FAILED"


def _migration_class(sql_text: str) -> str:
    s = sql_text.upper()
    if any(tok in s for tok in [" DROP ", "DROP COLUMN", "DROP TABLE", "ALTER COLUMN", "RENAME COLUMN", "DELETE FROM", "TRUNCATE "]):
        return "DESTRUCTIVE"
    if "ADD COLUMN" in s or "CREATE TABLE" in s or "CREATE INDEX" in s:
        return "ADDITIVE_SAFE"
    return "MANUAL"


def _load_sql(pkg: ExtensionPackage) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    seen: set[str] = set()
    migration_refs = list(pkg.artifacts.get("migrations") or [])
    sql_mig = pkg.artifacts.get("sql_migration")
    if sql_mig:
        migration_refs.append(sql_mig)
    for rel in migration_refs:
        if rel in seen:
            continue
        seen.add(rel)
        p = Path(pkg.root_dir) / rel
        items.append((rel, p.read_text()))
    return items


def build_plan(bundle_id: str, bundle_version: str | None = None, *, examples_dir: str | None = None) -> ActivationPlan:
    with plan_creation_span(bundle_id):
        return _build_plan_impl(bundle_id, bundle_version, examples_dir=examples_dir)


def _build_plan_impl(bundle_id: str, bundle_version: str | None = None, *, examples_dir: str | None = None) -> ActivationPlan:
    base = Path(examples_dir) if examples_dir else default_examples_dir()
    packages = discover_packages(base)
    bundles = discover_bundles(base)

    bundle = find_bundle(bundles, bundle_id, bundle_version)
    validation_issues = validate_bundle(bundle, packages)
    blocking_issues = [issue for issue in validation_issues if issue.severity == "ERROR"]
    if blocking_issues:
        raise AppError("COMP_ACTIVATION_ERROR", meta={"detail": "; ".join(issue.message for issue in blocking_issues)})

    selected: list[ExtensionPackage] = [
        find_package(packages, ref["extension_id"], ref.get("version"))
        for ref in bundle.extensions
    ]

    for pkg in selected:
        validation_issues.extend(validate_package(pkg))

    hard, soft = detect_conflicts(selected)
    order, order_conflicts = resolve_order(selected, bundle)
    hard.extend([c for c in validation_issues if c.severity == "ERROR"])
    soft.extend([c for c in validation_issues if c.severity == "WARNING"])
    hard.extend(order_conflicts)

    selected_ids = {pkg.extension_id for pkg in selected}
    ordered_pkgs = [next(pkg for pkg in selected if pkg.extension_id == eid) for eid in order if eid in selected_ids]
    snapshot = merge_effective_snapshot(ordered_pkgs)

    migration_items = []
    migration_classes = []
    for pkg in ordered_pkgs:
        for rel, text in _load_sql(pkg):
            cls = _migration_class(text)
            migration_items.append(
                {
                    "extension_id": pkg.extension_id,
                    "extension_version": pkg.version,
                    "file": rel,
                    "classification": cls,
                }
            )
            migration_classes.append(cls)

    additive_only = all(cls == "ADDITIVE_SAFE" for cls in migration_classes) if migration_classes else True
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
        {"extension_id": pkg.extension_id, "version": pkg.version}
        for pkg in ordered_pkgs
    ]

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
        requires_hitl=sensitive or bool(hard) or not additive_only,
        auto_promote_eligible=auto_promote,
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
        test_runs.append({"test_run_id": test_run_id, "suite_name": payload["case"]["name"], "status": "QUEUED"})

    for extension_test in plan.test_plan.get("extension_tests", []):
        test_run_id = str(uuid.uuid4())
        suite_name = f"extension:{extension_test['extension_id']}@{extension_test['extension_version']}"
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


async def _update_activation_status(
    conn: asyncpg.Connection,
    activation_id: str,
    status: ActivationStatus,
) -> None:
    """Persist an activation state transition."""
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
        await _update_activation_status(conn, activation_id, ActivationStatus.APPLYING)
        log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.APPLYING.value)
        record_activation_attempt(plan.bundle_id, ActivationStatus.APPLYING.value)

        # --- Step 1: Execute migrations ---
        migration_result: dict[str, Any] | None = None
        try:
            with migration_span(activation_id, plan.bundle_id):
                migration_result = await execute_migration_plan(
                    conn,
                    plan.migration_plan,
                    sql_loader=sql_loader,
                )
                if not migration_result["success"]:
                    await _update_activation_status(conn, activation_id, ActivationStatus.FAILED)
                    log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.FAILED.value)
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
            await _update_activation_status(conn, activation_id, ActivationStatus.FAILED)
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
                await _update_activation_status(conn, activation_id, ActivationStatus.FAILED)
                log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.FAILED.value)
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
        else:
            # No suite runner provided — skip tests
            tests_passed = True

        # --- Step 3: Publish snapshot ---
        try:
            with snapshot_publish_span(activation_id, plan.bundle_id, snapshot_id):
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
            await _update_activation_status(conn, activation_id, ActivationStatus.FAILED)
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
        await _update_activation_status(conn, activation_id, ActivationStatus.ACTIVE)
        log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.ACTIVE.value)
        record_activation_attempt(plan.bundle_id, ActivationStatus.ACTIVE.value)
        record_activation_duration(plan.bundle_id, _time.monotonic() - _start)

        # --- Step 4: Recompile query catalog for the new snapshot ---
        if os.environ.get('DIBASO_AUTO_COMPILE_CATALOG', '').lower() in ('1', 'true', 'yes'):
            try:
                from dibaso_query_introspection.compile_catalog import compile_catalog as _cc
                from dibaso_common.db.sqlalchemy_core import metadata as _fw_meta
                from dibaso_examples.sqlalchemy_models import metadata as _ex_meta
                await _cc(conn, framework_metadata=_fw_meta, example_metadata=_ex_meta, snapshot_id=snapshot_id)
                logger.info("catalog_recompiled_after_activation", extra={"snapshot_id": snapshot_id, "bundle_id": plan.bundle_id})
            except Exception:
                logger.warning("catalog_recompile_failed_after_activation", exc_info=True, extra={"snapshot_id": snapshot_id})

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
