"""Admission evaluator: REAL OPA + deterministic Python mirror (plan 165 G1).

``evaluate_admission`` prefers the ``opa`` binary (the authoritative Rego
policy). When ``opa`` is unavailable the deterministic Python mirror is used
so the gate is always enforceable. The two are pinned together by
``tests/contracts/test_extension_admission_policy.py``.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .contract import AdmissionDecision, AdmissionReason, ExtensionAdmissionInput

OPA_POLICY_DIR = Path(__file__).resolve().parents[5] / "policy" / "extension_admission"


def opa_available() -> bool:
    """True when the ``opa`` binary is on PATH (mirrors DIBASO_AI_LIVE gating)."""
    return shutil.which("opa") is not None


def _opa_eval(doc: dict[str, Any]) -> dict[str, Any]:
    """Evaluate the Rego ``decision`` rule via ``opa eval`` (subprocess)."""
    cmd = [
        "opa",
        "eval",
        "--format",
        "json",
        "--stdin-input",
        "--data",
        str(OPA_POLICY_DIR),
        "data.extension_admission.decision",
    ]
    proc = subprocess.run(  # noqa: S603 — fixed argv, no shell, trusted policy dir
        cmd,
        input=json.dumps(doc),
        capture_output=True,
        text=True,
        check=True,
    )
    parsed = json.loads(proc.stdout)
    # opa eval result shape: {"result":[{"expressions":[{"value": <decision>}]}]}
    return parsed["result"][0]["expressions"][0]["value"]


def evaluate_admission_python(inp: ExtensionAdmissionInput) -> AdmissionDecision:
    """Deterministic Python mirror of ``policy/extension_admission/admission.rego``.

    MUST stay byte-for-byte equivalent (same reason codes, same DENY>WARN
    precedence) to the Rego policy.
    """
    denies: list[AdmissionReason] = []
    warns: list[AdmissionReason] = []

    # DENY ---------------------------------------------------------------
    for collision in inp.i18n.namespace_collisions:
        denies.append(
            AdmissionReason(
                "EXT_NAMESPACE_COLLISION",
                f"i18n namespace prefix already owned: {collision}",
            )
        )
    for obj in inp.sql.framework_object_mutations:
        denies.append(
            AdmissionReason(
                "EXT_MIGRATION_FORBIDDEN_REF",
                f"migration mutates framework-owned object: {obj}",
            )
        )
    for obj in inp.sql.out_of_schema_objects:
        denies.append(
            AdmissionReason(
                "EXT_SCHEMA_ISOLATION",
                f"object created outside permitted schema: {obj}",
            )
        )
    if inp.sql.has_destructive and not inp.approvals.destructive_migration:
        denies.append(
            AdmissionReason(
                "EXT_DESTRUCTIVE_MIGRATION",
                "destructive migration requires explicit human approval",
            )
        )
    if inp.artifacts.has_inprocess_python:
        denies.append(
            AdmissionReason(
                "EXT_INPROCESS_CODE_FORBIDDEN",
                "capsule ships in-process Python; compute must run behind an MCP endpoint",
            )
        )
    allowset = set(inp.mcp.egress_allowlist)
    for host in inp.mcp.egress_hosts:
        if host not in allowset:
            denies.append(
                AdmissionReason(
                    "EXT_MCP_EGRESS_FORBIDDEN",
                    f"MCP egress host not on allowlist: {host}",
                )
            )
    if inp.tests.count == 0:
        denies.append(
            AdmissionReason("EXT_TESTS_REQUIRED", "extension must ship at least one test")
        )
    if inp.context.production and not inp.provenance.signed:
        denies.append(
            AdmissionReason(
                "EXT_PROVENANCE_REQUIRED",
                "production activation requires a signed capsule",
            )
        )
    if inp.context.production and not inp.provenance.has_provenance:
        denies.append(
            AdmissionReason(
                "EXT_PROVENANCE_REQUIRED", "production activation requires SLSA provenance"
            )
        )
    if inp.context.production and not inp.provenance.has_sbom:
        denies.append(
            AdmissionReason("EXT_SBOM_REQUIRED", "production activation requires an SBOM")
        )
    if not inp.lifecycle.has_uninstall_path:
        denies.append(
            AdmissionReason(
                "EXT_UNINSTALL_PATH_REQUIRED",
                "extension must declare an uninstall/deactivation path",
            )
        )

    # WARN ---------------------------------------------------------------
    if inp.sql.has_backfill:
        warns.append(
            AdmissionReason(
                "EXT_BACKFILL_ADVISORY",
                "migration requires a backfill; verify zero-downtime expand/contract phases",
            )
        )
    if not inp.context.production and inp.tests.e2e_count == 0:
        warns.append(
            AdmissionReason(
                "EXT_NO_E2E_SCENARIOS",
                "no e2e scenarios declared; preview coverage will be limited",
            )
        )

    if denies:
        verdict = "DENY"
    elif warns:
        verdict = "WARN"
    else:
        verdict = "ALLOW"
    return AdmissionDecision(verdict=verdict, denies=_ordered(denies), warns=_ordered(warns))


def _ordered(reasons: list[AdmissionReason]) -> tuple[AdmissionReason, ...]:
    return tuple(sorted(set(reasons), key=lambda r: (r.code, r.message)))


def evaluate_admission(
    inp: ExtensionAdmissionInput, *, prefer_opa: bool = True
) -> AdmissionDecision:
    """Evaluate admission. Uses real OPA when available, else the Python mirror.

    Set ``DIBASO_ADMISSION_FORCE_PYTHON=1`` to force the mirror (used by parity
    tests that must compare both engines deterministically).
    """
    force_python = os.environ.get("DIBASO_ADMISSION_FORCE_PYTHON", "").strip() in {
        "1",
        "true",
        "True",
    }
    if prefer_opa and not force_python and opa_available():
        payload = _opa_eval(inp.to_input_document())
        return AdmissionDecision.from_opa(payload)
    return evaluate_admission_python(inp)
