# Core Composition Framework (CCF)

The Core Composition Framework lets dibaso include selected extensions in the effective application model
without copying them into the base code.

## Why it exists

- keep the foundation core stable and upgradeable
- allow selected extensions to ship as built-in bundles
- validate conflicts and establish deterministic execution order
- compile an effective snapshot once and serve it at runtime
- persist an activation plan and queue tests before downstream runtime apply
- preserve auditability of what was composed and why

## Core concepts

### Extension Package
Atomic installable unit. Contains:
- extension manifest
- metadata patches
- UI diffs
- MCP diffs
- migrations
- generated tests

### Bundle
Curated selection of extension packages, plus optional ordering overrides.

### Activation Plan
Computed result of dependency resolution, conflict detection, deterministic ordering,
migration classification, and test planning. The current public framework persists this plan
and uses it to queue downstream execution; it does not immediately apply the runtime snapshot.

### Effective Snapshot
Compiled runtime-ready merged metadata, UI schema, MCP schema, and security metadata.

## Hard conflicts
Activation stops when:
- same logical field is defined incompatibly
- same MCP tool field is rewritten incompatibly
- a cycle exists in dependency/ordering graph
- a package declares explicit conflicts with another selected package

## Soft collisions
Allowed but ordered:
- two UI patches against same section/anchor
- multiple additive tool patches that do not redefine the same field differently

## Security
Every extension must declare:
- data classification
- portal visibility
- whether HITL is required for activation
- required secrets/external dependencies

The planner escalates the bundle to HITL if any included package requires HITL or is
otherwise not auto-promotable.

## Performance model
Composition is **offline / activation-time**:
- snapshots are compiled once
- activation records the compiled snapshot and queues validation work
- runtime consumes the effective snapshot after a downstream apply/promotion step
- patch chains are not evaluated per request

This prevents extension-on-extension overhead from harming hot-path OLTP requests.
