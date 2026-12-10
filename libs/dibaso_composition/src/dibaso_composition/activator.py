"""Builds activation plans and runs a staged activation: migrations, test-run rows, snapshot publication."""

import json
import logging
import os
import time
import uuid
from enum import Enum
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.ownership.prefix_registry import is_framework_ui_key
from dibaso_query_contracts.models import FieldClassification

from .admission import ExtensionAdmissionInput, evaluate_admission
from .admission.contract import ArtifactFacts as AdmissionArtifactFacts
from .admission.contract import I18nFacts as AdmissionI18nFacts
from .admission.contract import McpFacts as AdmissionMcpFacts
from .admission.contract import SqlFacts as AdmissionSqlFacts
from .admission.contract import TestFacts as AdmissionTestFacts
from .agent_web_tools import platform_egress_allowlist
from .artifact.capsule import payload_files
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

STANDARD_TEST_SUITE = [
    {
        "name": "framework_rls_isolation",
        "type": "integration",
        "source": "tests/integration/test_rls_isolation.py",
        "description": "Verify tenant isolation remains intact under PostgreSQL RLS.",
    },
    {
        "name": "framework_inventory_scenario",
        "type": "integration",
        "source": "tests/integration/test_inventory_scenario.py",
        "description": "Verify the reference inventory process scenario still balances correctly.",
    },
    {
        "name": "framework_master_data_duplicate_detection",
        "type": "integration",
        "source": "tests/integration/test_master_data_example.py",
        "description": "Verify deduplicated party/location behaviour remains stable.",
    },
]

_example_metadata = None


def set_example_metadata(metadata) -> None:
    """Domain SQLAlchemy metadata for the post-activation catalog recompile; the composition root sets it."""
    global _example_metadata
    _example_metadata = metadata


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

    classifier = SqlClassifier()
    ledger = OwnershipLedger()
    framework_objects = set(FRAMEWORK_OWNED_OBJECTS)
    migration_items: list[dict[str, Any]] = []
    migration_classes: list[str] = []
    migration_sql: dict[str, str] = {}
    unlabelled_columns: list[str] = []
    for pkg in ordered_pkgs:
        labelled = {
            f"{c.get('table_fqn')}.{c.get('column_name')}"
            for c in pkg.catalog_columns
            if c.get("classification") in FieldClassification
        }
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
            unlabelled_columns += [
                c for c in classifier.created_columns(sql_text) if c not in labelled
            ]
            try:
                ledger.record(
                    extension_id=node.extension_id,
                    extension_version=node.extension_version,
                    artifact_kind="migration",
                    artifact_key=node.id,
                    checksum=node.checksum,
                )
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

    for pkg in ordered_pkgs:
        root = Path(pkg.root_dir)
        for py_file in (p for p in payload_files(root) if p.suffix == ".py"):
            rel_parts = py_file.relative_to(root).parts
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
            try:
                payload = pkg.artifact_json(tests_ref)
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
            unlabelled_columns=unlabelled_columns,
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
    suites = [
        (
            str(case.get("name") or "framework_standard_suite"),
            {"kind": "standard_suite_case", "case": case, "status": "QUEUED"},
        )
        for case in plan.test_plan.get("standard_suite", [])
    ] + [
        (
            f"extension:{test['extension_id']}@{test['extension_version']}",
            {"kind": "extension_suite", "suite": test, "status": "QUEUED"},
        )
        for test in plan.test_plan.get("extension_tests", [])
    ]
    test_runs: list[dict[str, Any]] = []
    for suite_name, payload in suites:
        test_run_id = str(uuid.uuid4())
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
    """Execute a full activation: migrations → test suite → snapshot publication."""
    activation_id = activation_result["activation_id"]
    snapshot_id = activation_result["snapshot_id"]
    start = time.monotonic()
    migration_result: dict[str, Any] | None = None
    tests_passed: bool | None = None

    async def finish(status: ActivationStatus, failure: str, **result: Any) -> dict[str, Any]:
        await update_activation_status(conn, activation_id, status)
        log_activation_transition(activation_id, plan.bundle_id, status.value)
        if failure:
            record_activation_failure(plan.bundle_id, failure)
        else:
            record_activation_attempt(plan.bundle_id, status.value)
        record_activation_duration(plan.bundle_id, time.monotonic() - start)
        return {
            "activation_id": activation_id,
            "status": status.value,
            "migrations_executed": True,
            "migration_result": migration_result,
            "tests_passed": tests_passed,
            "snapshot_published": False,
            "applied_to_runtime": False,
            **result,
        }

    with activation_span(activation_id, plan.bundle_id):
        await update_activation_status(conn, activation_id, ActivationStatus.APPLYING)
        log_activation_transition(activation_id, plan.bundle_id, ActivationStatus.APPLYING.value)
        record_activation_attempt(plan.bundle_id, ActivationStatus.APPLYING.value)

        try:
            with migration_span(activation_id, plan.bundle_id):
                async with conn.transaction():
                    migration_result = await execute_migration_plan(
                        conn, plan.migration_plan, sql_loader=sql_loader
                    )
        except Exception:
            logger.exception("activation_migration_failed", extra={"activation_id": activation_id})
            return await finish(
                ActivationStatus.FAILED, "migration_exception", migrations_executed=False
            )
        if not migration_result["success"]:
            return await finish(ActivationStatus.FAILED, "migration", migrations_executed=False)

        if suite_runner is not None:
            test_result: Any = None
            with suite_run_span(activation_id, plan.bundle_id):
                suite_start = time.monotonic()
                try:
                    test_result = suite_runner(plan)
                    tests_passed = bool(getattr(test_result, "passed", test_result))
                except Exception:
                    logger.exception(
                        "activation_suite_run_failed", extra={"activation_id": activation_id}
                    )
                    tests_passed = False
                record_suite_run_duration(plan.bundle_id, time.monotonic() - suite_start)
            if not tests_passed:
                return await finish(
                    ActivationStatus.FAILED,
                    "suite_run",
                    test_result=getattr(test_result, "to_dict", lambda: None)(),
                )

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
                "activation_snapshot_publish_failed", extra={"activation_id": activation_id}
            )
            return await finish(ActivationStatus.FAILED, "snapshot_publish")

        result = await finish(
            ActivationStatus.ACTIVE,
            "",
            snapshot_published=True,
            snapshot_result=snapshot_pub,
            applied_to_runtime=True,
        )
        if os.environ.get("DIBASO_AUTO_COMPILE_CATALOG", "").lower() in ("1", "true", "yes"):
            try:
                from dibaso_common.db.sqlalchemy_core import metadata as _fw_meta
                from dibaso_query_introspection.compile_catalog import compile_catalog as _cc

                await _cc(
                    conn,
                    framework_metadata=_fw_meta,
                    example_metadata=_example_metadata,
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

        return result
