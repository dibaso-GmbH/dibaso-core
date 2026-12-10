package extension_admission

# Plan 165 G1 — extension capsule admission policy.
#
# Input contract (ExtensionAdmissionInput): see
# libs/dibaso_composition/.../admission/contract.py. The package produces a
# structured decision:
#
#   decision := {
#     "verdict": "ALLOW" | "DENY" | "WARN",
#     "denies":  [ {code, message}, ... ],
#     "warns":   [ {code, message}, ... ],
#   }
#
# DENY always wins over WARN; WARN over ALLOW. Reason codes mirror the
# platform AppError taxonomy so the host can localise them.

import rego.v1

default verdict := "ALLOW"

verdict := "DENY" if count(deny_reasons) > 0

verdict := "WARN" if {
	count(deny_reasons) == 0
	count(warn_reasons) > 0
}

decision := {
	"verdict": verdict,
	"denies": deny_reasons,
	"warns": warn_reasons,
}

# ── DENY rules ──────────────────────────────────────────────────────────

# Namespace ownership: any i18n namespace prefix collision is a hard deny.
deny_reasons contains {"code": "EXT_NAMESPACE_COLLISION", "message": msg} if {
	some collision in input.i18n.namespace_collisions
	msg := sprintf("i18n namespace prefix already owned: %v", [collision])
}

# DB object ownership: creating/mutating a framework-owned object.
deny_reasons contains {"code": "EXT_MIGRATION_FORBIDDEN_REF", "message": msg} if {
	some obj in input.sql.framework_object_mutations
	msg := sprintf("migration mutates framework-owned object: %v", [obj])
}

# Schema isolation: any created object outside the permitted schemas.
deny_reasons contains {"code": "EXT_SCHEMA_ISOLATION", "message": msg} if {
	some obj in input.sql.out_of_schema_objects
	msg := sprintf("object created outside permitted schema: %v", [obj])
}

# Every column a migration creates states its classification in the manifest (plan 199 C3).
deny_reasons contains {"code": "EXT_COLUMN_CLASSIFICATION_REQUIRED", "message": msg} if {
	some column in input.sql.unlabelled_columns
	msg := sprintf("column has no classification in catalog_metadata.columns: %v", [column])
}

# Forbidden / destructive SQL without explicit human approval.
deny_reasons contains {"code": "EXT_DESTRUCTIVE_MIGRATION", "message": msg} if {
	input.sql.has_destructive
	not input.approvals.destructive_migration
	msg := "destructive migration requires explicit human approval"
}

# In-process Python is never allowed.
deny_reasons contains {"code": "EXT_INPROCESS_CODE_FORBIDDEN", "message": msg} if {
	input.artifacts.has_inprocess_python
	msg := "capsule ships in-process Python; compute must run behind an MCP endpoint"
}

# MCP egress must be allowlisted.
deny_reasons contains {"code": "EXT_MCP_EGRESS_FORBIDDEN", "message": msg} if {
	some host in input.mcp.egress_hosts
	not host_allowed(host)
	msg := sprintf("MCP egress host not on allowlist: %v", [host])
}

# Tests are mandatory.
deny_reasons contains {"code": "EXT_TESTS_REQUIRED", "message": msg} if {
	input.tests.count == 0
	msg := "extension must ship at least one test"
}

# Production promotion requires signature + provenance + SBOM.
deny_reasons contains {"code": "EXT_PROVENANCE_REQUIRED", "message": msg} if {
	input.context.production
	not input.provenance.signed
	msg := "production activation requires a signed capsule"
}

deny_reasons contains {"code": "EXT_PROVENANCE_REQUIRED", "message": msg} if {
	input.context.production
	not input.provenance.has_provenance
	msg := "production activation requires SLSA provenance"
}

deny_reasons contains {"code": "EXT_SBOM_REQUIRED", "message": msg} if {
	input.context.production
	not input.provenance.has_sbom
	msg := "production activation requires an SBOM"
}

# ── WARN rules ──────────────────────────────────────────────────────────

# Additive-requires-backfill is allowed but flagged for operator attention.
warn_reasons contains {"code": "EXT_BACKFILL_ADVISORY", "message": msg} if {
	input.sql.has_backfill
	msg := "migration requires a backfill; verify zero-downtime expand/contract phases"
}

# No e2e scenarios is a soft signal (allowed in non-production).
warn_reasons contains {"code": "EXT_NO_E2E_SCENARIOS", "message": msg} if {
	not input.context.production
	input.tests.e2e_count == 0
	msg := "no e2e scenarios declared; preview coverage will be limited"
}

# ── helpers ─────────────────────────────────────────────────────────────

host_allowed(host) if {
	some allowed in input.mcp.egress_allowlist
	host == allowed
}
