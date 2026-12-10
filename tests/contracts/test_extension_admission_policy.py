"""Plan 165 G1 — extension admission policy contract tests.

The deterministic Python mirror is asserted directly. When the ``opa`` binary
is present, the same fixtures are evaluated through the REAL Rego policy and
the verdict + reason codes MUST match the mirror (parity). When ``opa`` is
absent the live conformance is skipped (mirrors ``DIBASO_AI_LIVE`` gating),
but the mirror is always exercised.
"""

from __future__ import annotations

import pytest
from dibaso_composition.admission import (
    ExtensionAdmissionInput,
    evaluate_admission,
    evaluate_admission_python,
    opa_available,
)
from dibaso_composition.admission.contract import (
    AdmissionContext,
    ArtifactFacts,
    I18nFacts,
    McpFacts,
    ProvenanceFacts,
    SqlFacts,
    TestFacts,
)


def _clean_input(**overrides) -> ExtensionAdmissionInput:
    """A capsule that ALLOWs in non-production with sensible defaults."""
    base = ExtensionAdmissionInput(
        extension_id="demo-ext",
        version="1.0.0",
        tests=TestFacts(count=3, e2e_count=2),
    )
    for k, v in overrides.items():
        setattr(base, k, v)
    return base


# ── mirror behaviour ──────────────────────────────────────────────────


def test_clean_capsule_allows() -> None:
    d = evaluate_admission_python(_clean_input())
    assert d.verdict == "ALLOW"
    assert d.allowed


def test_duplicate_namespace_is_deny() -> None:
    d = evaluate_admission_python(_clean_input(i18n=I18nFacts(namespace_collisions=["customer."])))
    assert d.verdict == "DENY"
    assert "EXT_NAMESPACE_COLLISION" in d.reason_codes()


def test_public_schema_object_is_deny() -> None:
    d = evaluate_admission_python(
        _clean_input(sql=SqlFacts(out_of_schema_objects=["public.thing"]))
    )
    assert d.verdict == "DENY"
    assert "EXT_SCHEMA_ISOLATION" in d.reason_codes()


def test_framework_object_mutation_is_deny() -> None:
    d = evaluate_admission_python(
        _clean_input(sql=SqlFacts(framework_object_mutations=["platform.tenant"]))
    )
    assert d.verdict == "DENY"
    assert "EXT_MIGRATION_FORBIDDEN_REF" in d.reason_codes()


def test_inprocess_python_is_deny() -> None:
    d = evaluate_admission_python(_clean_input(artifacts=ArtifactFacts(has_inprocess_python=True)))
    assert d.verdict == "DENY"
    assert "EXT_INPROCESS_CODE_FORBIDDEN" in d.reason_codes()


def test_unallowlisted_mcp_egress_is_deny() -> None:
    d = evaluate_admission_python(
        _clean_input(
            mcp=McpFacts(egress_hosts=["evil.example.com"], egress_allowlist=["scorer.internal"])
        )
    )
    assert d.verdict == "DENY"
    assert "EXT_MCP_EGRESS_FORBIDDEN" in d.reason_codes()


def test_allowlisted_mcp_egress_passes() -> None:
    d = evaluate_admission_python(
        _clean_input(
            mcp=McpFacts(egress_hosts=["scorer.internal"], egress_allowlist=["scorer.internal"])
        )
    )
    assert d.verdict == "ALLOW"


def test_no_tests_is_deny() -> None:
    d = evaluate_admission_python(_clean_input(tests=TestFacts(count=0)))
    assert d.verdict == "DENY"
    assert "EXT_TESTS_REQUIRED" in d.reason_codes()


def test_destructive_without_approval_is_deny() -> None:
    d = evaluate_admission_python(_clean_input(sql=SqlFacts(has_destructive=True)))
    assert d.verdict == "DENY"
    assert "EXT_DESTRUCTIVE_MIGRATION" in d.reason_codes()


def test_production_requires_signature_and_sbom() -> None:
    d = evaluate_admission_python(
        _clean_input(
            context=AdmissionContext(production=True),
            provenance=ProvenanceFacts(signed=False, has_sbom=False),
        )
    )
    assert d.verdict == "DENY"
    assert {"EXT_PROVENANCE_REQUIRED", "EXT_SBOM_REQUIRED"} <= d.reason_codes()


def test_production_requires_provenance() -> None:
    d = evaluate_admission_python(
        _clean_input(
            context=AdmissionContext(production=True),
            provenance=ProvenanceFacts(signed=True, has_sbom=True, has_provenance=False),
        )
    )
    assert d.verdict == "DENY"
    assert "EXT_PROVENANCE_REQUIRED" in d.reason_codes()


def test_reasons_are_deduplicated_and_sorted() -> None:
    d = evaluate_admission_python(
        _clean_input(mcp=McpFacts(egress_hosts=["b.example", "a.example", "b.example"]))
    )
    assert [r.message for r in d.denies] == [
        "MCP egress host not on allowlist: a.example",
        "MCP egress host not on allowlist: b.example",
    ]


def test_backfill_is_warn_not_deny() -> None:
    d = evaluate_admission_python(_clean_input(sql=SqlFacts(has_backfill=True)))
    assert d.verdict == "WARN"
    assert "EXT_BACKFILL_ADVISORY" in d.reason_codes()


def test_deny_wins_over_warn() -> None:
    d = evaluate_admission_python(
        _clean_input(sql=SqlFacts(has_backfill=True, out_of_schema_objects=["public.x"]))
    )
    assert d.verdict == "DENY"


def test_unlabelled_column_is_deny() -> None:
    d = evaluate_admission_python(
        _clean_input(sql=SqlFacts(unlabelled_columns=["mdm.x.b", "mdm.x.a"]))
    )
    assert d.verdict == "DENY"
    assert [r.message.rsplit(" ", 1)[1] for r in d.denies] == ["mdm.x.a", "mdm.x.b"]
    assert d.reason_codes() == {"EXT_COLUMN_CLASSIFICATION_REQUIRED"}


# ── REAL OPA parity (availability-gated) ────────────────────────────────

_OPA_FIXTURES = [
    _clean_input(),
    _clean_input(i18n=I18nFacts(namespace_collisions=["customer."])),
    _clean_input(sql=SqlFacts(out_of_schema_objects=["public.thing"])),
    _clean_input(sql=SqlFacts(unlabelled_columns=["mdm.x.b", "mdm.x.a"])),
    _clean_input(artifacts=ArtifactFacts(has_inprocess_python=True)),
    _clean_input(sql=SqlFacts(has_backfill=True)),
    _clean_input(
        context=AdmissionContext(production=True),
        provenance=ProvenanceFacts(signed=True, has_sbom=True, has_provenance=True),
    ),
    _clean_input(
        context=AdmissionContext(production=True),
        provenance=ProvenanceFacts(signed=True, has_sbom=True),
    ),
    _clean_input(mcp=McpFacts(egress_hosts=["b.example", "a.example", "b.example"])),
    _clean_input(
        sql=SqlFacts(has_destructive=True, out_of_schema_objects=["public.b", "public.a"]),
        tests=TestFacts(count=0),
    ),
]


@pytest.mark.skipif(
    not opa_available(), reason="opa binary not installed; skipping live Rego parity"
)
@pytest.mark.parametrize("inp", _OPA_FIXTURES)
def test_opa_matches_python_mirror(inp: ExtensionAdmissionInput) -> None:
    opa_decision = evaluate_admission(inp, prefer_opa=True)
    py_decision = evaluate_admission_python(inp)
    assert opa_decision == py_decision
