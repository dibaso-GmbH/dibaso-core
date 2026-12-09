# dibaso_composition

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`dibaso_composition` implements the **Core Composition Framework (CCF)** for the public repo.

## Responsibilities
- discover extension packages and bundles
- validate manifests
- detect hard conflicts and soft collisions
- compute deterministic ordering
- merge effective metadata/UI/MCP/security snapshots
- create and persist activation plans

## Current scope
This package implements planning, merging, persistence, activation recording and activation execution. `POST /v1/extensions/activate` starts the `extension-approval` workflow (`examples/workflows/extension_approval.yaml`): static admission, preview gate, artifact verification, human approval, `stage` (IN_APPROVAL → STAGED) and `promote` (STAGED → APPLYING → ACTIVE/FAILED). `promote` runs the bundle's extension SQL migrations from the plan (`plan.migration_sql`) and publishes the runtime snapshot. No extension test suite runs in `promote`: `execute_activation` gates on a `suite_runner` only when a caller passes one, and reports `tests_passed: null` otherwise. Unpackaged (no capsule tarball) activations pass artifact verification only with `DIBASO_EXTENSION_DEV_MODE=1` outside production.

## Key modules
- `registry.py` — extension/bundle discovery
- `validator.py` — manifest validation
- `conflict_detector.py` — hard/soft conflict detection
- `planner.py` — dependency resolution and ordering
- `merger.py` — effective snapshot merging
- `activator.py` — plan building, activation recording, and **execution orchestration**
- `migrator.py` — migration **execution** (classification lives in `sql_classifier.py`)
- `snapshot.py` — hashing and **runtime publication**

## Related docs
- `docs/architecture/core_composition_framework.md`
- `docs/architecture/extension_activation_runtime.md`
- `libs/dibaso_composition/AGENT_CHECKLIST.md`
- `examples/customer_master_data_pack/README.md`

## Event envelope integration

When the collaboration infrastructure (006) is available, extension lifecycle operations should emit `EventEnvelope` records from `dibaso_common.eventing`.  Recommended event types:

| Lifecycle event | `type` string | `category` | When emitted |
|----------------|--------------|-----------|-------------|
| Extension activated | `extension.activated` | `EXTENSION` | After successful activation |
| Extension deactivated | `extension.deactivated` | `EXTENSION` | After deactivation |
| Snapshot created | `extension.snapshot.created` | `EXTENSION` | After snapshot is persisted |
| Review requested | `extension.review.requested` | `EXTENSION` | When review workflow starts |
| Review completed | `extension.review.completed` | `EXTENSION` | When review is approved/rejected |

These envelope records can be:
- Emitted over SSE for live activation progress feedback
- Fan-out to notification inbox for relevant stakeholders
- Referenced by `resource_urn` for comments/annotations (006)

**Important:** This is a convention guide only.  No code changes to `activator.py`, `snapshot.py`, or any composition module are made in this plan.  Code changes will happen when 006 is implemented and the collaboration infrastructure is available.
