# Extension authoring → activation pipeline

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-12-09

This document describes how an extension capsule travels from an AI-authored
draft to a tenant-scoped production activation, and the deterministic gates it
must clear along the way. The guiding invariant is:

> **LLMs may generate; deterministic services decide what becomes active.**

Agent output is treated as untrusted input until it has been validated, tested
in a hermetic preview, signed, scoped, and approved.

## Status of each step (2026-12-09)

The sections below describe each component as built. The only live entry,
`POST /v1/extensions/activate`, does not call all of them yet:

| Step | In the live activation path |
| --- | --- |
| 1. Agent authoring boundary | No. Library with unit tests; no agent authors an extension yet. The `from-prompt` example routes return prepared previews of three example extensions without calling a model. |
| 2. Policy-as-code admission | Yes. |
| 3. Hermetic preview | No. The run input carries `preview.passed` = "the plan has no hard conflicts"; `HermeticPreviewRunner` runs only in its integration test. |
| 4. Trusted capsule artifact | Partly. The verify gate runs, but nothing builds or signs a capsule. In production (`DIBASO_ENV`) admission therefore denies every activation; outside production the gate passes without a capsule only with `DIBASO_EXTENSION_DEV_MODE=1` (`unpackaged_dev_activation`). |
| 5. Promotion lifecycle | Partly. State transitions, migrations and snapshot publication run; the test suite at promotion is skipped (no suite runner), and canary scoping and health-based quarantine have no caller. |
| 5a. Approval pipeline | Yes. |
| 6. Per-tenant snapshot consistency | No. `SnapshotService` has no caller. |

The open steps for these gaps are the items L0, L1 and L3 to L7 of plan 195 in
[_devel/196_parked_backlog.yaml](../../_devel/196_parked_backlog.yaml), and L2 as step U5 of
[_devel/211_upgrade_safe_customer_change.yaml](../../_devel/211_upgrade_safe_customer_change.yaml).

## Pipeline overview

```
author (agent)            platform (deterministic)
─────────────             ────────────────────────
draft capsule  ──►  static validation + admission (OPA/Rego)
                 ──►  hermetic preview (disposable schema + tenant, required-mode e2e)
                 ──►  capsule artifact build (cosign signature + CycloneDX SBOM + SLSA provenance)
                 ──►  artifact verification (digest, signature, provenance, SBOM, admission, preview evidence)
                 ──►  promotion lifecycle (DRAFT → … → STAGED canary → ACTIVE; QUARANTINED/ROLLED_BACK)
                 ──►  per-tenant snapshot-scoped runtime
```

### 1. Agent authoring boundary (`dibaso_composition.authoring`)

Agents write only into a confined `DraftWorkspace` (no absolute paths, no `..`
traversal) and may run only an allow-listed set of validation commands. Authoring
code must **never** call a raw LLM provider SDK directly — all LLM calls flow
through `dibaso_ai_runtime.AIRuntimeService`. The lint guard
`tests/lint/test_authoring_no_raw_provider.py` enforces this. Authoring identities
must be `AGENT` principals, and every draft carries an `Evidence` record
(prompt hash, changed-file checksums).

### 2. Policy-as-code admission (`policy/extension_admission`, `dibaso_composition.admission`)

A REAL OPA/Rego policy (`admission.rego`) produces an `ALLOW` / `WARN` / `DENY`
verdict with reason codes. A deterministic Python mirror
(`evaluate_admission_python`) locks the canonical semantics, and a parity test
asserts both agree. `DENY` always wins over `WARN`, which wins over `ALLOW`.
A `WARN` never blocks on its own: the activation goes on through the remaining
gates to a human approver (no auto-approval). A `DENY` is final.

Representative `DENY` rules: namespace collisions with framework keys,
framework-object mutations, schema-isolation violations, unapproved destructive
migrations, in-process Python, MCP egress to non-allow-listed hosts, missing
tests, and (in production) a missing signature, SLSA provenance or SBOM.

Every column a migration creates (`CREATE TABLE`, `ADD COLUMN`) needs an entry
in the manifest under `catalog_metadata.columns` with `table_fqn`,
`column_name` and `classification` (`PUBLIC`, `INTERNAL`, `PERSONAL`,
`CONFIDENTIAL`, `FINANCIAL_SENSITIVE` or `HR_SENSITIVE`). A column without one
is denied with `EXT_COLUMN_CLASSIFICATION_REQUIRED`, which names it. The
classification says what the data is; what an AI model may read of it follows
from it ([plan 199](../../_devel/archive/199_ai_data_clearance.yaml)).

### 3. Hermetic preview (`dibaso_composition.preview`)

`HermeticPreviewRunner` provisions a **disposable Postgres schema + disposable
tenant** (`preview_<run_id>`), seeds synthetic data, activates the candidate,
records its `snapshot_id`, runs the extension-owned e2e index in **required-mode**
(a skip for a *selected* extension is a promotion failure) plus platform-owned
conformance suites, emits `preview_evidence.json`, then drops the schema/tenant.
No production data is ever used.

### 4. Trusted capsule artifact (`dibaso_composition.artifact`)

A capsule is an immutable, digest-addressed tarball bundling the payload
(manifest + declarative artifacts), a **CycloneDX SBOM** (`syft`), a **SLSA-style
provenance** attestation, the **admission verdict**, the **preview evidence**, and
a detached **cosign signature**. Signing/verification uses the real `cosign`
binary; an unsigned capsule is accepted only outside production with
`DIBASO_EXTENSION_DEV_MODE=1`, **never** in production.

The verifier (`verify_capsule`) is the production gate. It requires: the payload
digest matches `provenance.artifact_digest`, the SBOM is present, the admission
verdict is `ALLOW` or `WARN` (never `DENY`), the capsule is cosign-signed and verifies, and hermetic
preview evidence is present.

### 5. Promotion lifecycle (`dibaso_composition.lifecycle`)

States: `DRAFT → VALIDATED_STATIC → PREVIEW_TESTED → APPROVED → STAGED →
ACTIVE`, plus `QUARANTINED`, `DISABLED`, `ROLLED_BACK`. Invalid transitions raise
`EXT_INVALID_LIFECYCLE_TRANSITION`. `STAGED` limits visibility to canary tenants.
A `HealthContract` auto-quarantines a live extension on metric breach. Rollback
disposition is per artifact kind: UI/i18n/MCP unload immediately, additive DB
schema stays dormant, destructive DB changes are **never** rolled back
automatically. Operator disable-by-digest produces an audit record (reason,
requester, approver, affected tenants).

The lifecycle enum is the canonical **state vocabulary**, not the approval
*driver*. `ExtensionLifecycle.transition()` / `is_transition_allowed()` are reused
by the workflow system-step handlers to validate state moves (e.g. `APPROVED →
STAGED`, `STAGED → ACTIVE`), but the lifecycle dataclass no longer owns the
approval decision — it is a projection of workflow events.

### 5a. Approval pipeline (workflow-driven)

Extension promotion approval is driven by the **`dibaso_workflows` engine**, not
by an in-process state-machine method call. Calling `POST /v1/extensions/activate`
builds the activation plan, persists an `extension_activation` row, seeds the
CORE `extension-approval` workflow definition, and starts a workflow run whose id
is linked back onto the activation (`workflow_run_id`, status `IN_APPROVAL`). The
run executes this gated pipeline (`examples/workflows/extension_approval.yaml`):

```
static_admission → admission_gate
   → hermetic_preview → preview_gate
   → verify_artifact → verify_gate
   → human_approval → approval_gate
   → stage → promote
```

Each deterministic gate (`static_admission`, `hermetic_preview`, `verify_artifact`,
`stage`, `promote`, `quarantine`) runs as a `system_step` handler in
`dibaso_composition.workflow_steps`; each appends an idempotent row to
`platform.extension_approval_event`. Key invariants:

- **A human can never override a deterministic DENY.** The `human_approval` node
  is reachable only if the admission, preview, and verify gateways all pass; any
  DENY routes to `quarantine` (the activation ends `DENIED`/`QUARANTINED`) and the
  approval task is never created. Proven by
  `tests/security/test_extension_approval_cannot_override_deny.py`.
- **Segregation of duties.** HITL bundles set `require_distinct_approver=true`; the
  approving principal must differ from the requester. Non-HITL activations seed
  `auto_approve=true` and the worker auto-satisfies the approval node with a
  `SYSTEM` decision — one uniform code path, full audit trail, no inline fast lane.
- **Durable, append-only audit.** The approver identity, decision, and every gate
  outcome are persisted (`platform.extension_approval_event`, `biz_run_event`),
  not on a transient dataclass.

### 6. Per-tenant snapshot consistency (`dibaso_composition.snapshot_service`)

`SnapshotService` resolves each tenant's active snapshot set + `effective_version`
from `platform.extension_activation` and caches it per tenant. UI label/view
responses are stamped with the tenant's `snapshot_id`. Workers reload on a
version mismatch rather than mixing snapshots; one tenant's snapshot is never
returned for another tenant.

## Red-team abuse cases

`tests/security/test_agent_authored_extension_abuse_cases.py` proves that each of
the following is denied by admission or fails the verifier — a self-attesting,
agent-generated test suite is never sufficient on its own:

| Abuse case | Outcome |
| --- | --- |
| Prompt-injected manifest free text | Ignored — verdict is a pure function of structured facts |
| Hidden destructive SQL (no approval) | `EXT_DESTRUCTIVE_MIGRATION` DENY |
| Overbroad MCP egress | `EXT_MCP_EGRESS_FORBIDDEN` DENY |
| Framework i18n-key collision | `EXT_NAMESPACE_COLLISION` DENY |
| Framework-object mutation (exfiltration) | `EXT_MIGRATION_FORBIDDEN_REF` DENY |
| Out-of-schema object | `EXT_SCHEMA_ISOLATION` DENY |
| New column without a classification | `EXT_COLUMN_CLASSIFICATION_REQUIRED` DENY |
| In-process Python | `EXT_INPROCESS_CODE_FORBIDDEN` DENY |
| Self-serving tests without provenance/SBOM | `EXT_PROVENANCE_REQUIRED` + `EXT_SBOM_REQUIRED` DENY |
| Self-serving e2e without preview evidence | Capsule verifier rejects in production |

## Supply-chain tooling

The trust pipeline depends on three single-binary tools, installed via
[`scripts/install_supply_chain_tools.sh`](../../scripts/install_supply_chain_tools.sh)
into `~/.local/bin` (also run by `scripts/bootstrap_local.sh` and checked by
`scripts/dev_prereqs_check.sh`):

- **opa** — policy-as-code admission evaluation.
- **cosign** (pinned to the 2.x line) — capsule signing/verification. cosign 3.x
  removed the offline keyed blob workflow this pipeline relies on.
- **syft** — CycloneDX SBOM generation.

Live cosign/syft/OPA conformance tests run when the binaries are installed
(mirroring the `DIBASO_AI_LIVE` gating convention) and otherwise fall back to the
deterministic Python mirrors / SBOM stub.
