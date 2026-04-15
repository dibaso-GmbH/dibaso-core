# README / AGENT_CHECKLIST Remediation Plan

**Last updated:** 2026-03-19  
**Repository baseline:** `dibaso-core v0.2.3`  
**Primary objective:** bring every human-facing `README.md` and agent-facing `AGENT_CHECKLIST.md` / checklist index into alignment with the current framework state, the signed-off Phase 0 baseline, and the revised multi-phase roadmap.

## 1. Why this plan exists

The repository now contains a large documentation surface:

- top-level governance docs
- service READMEs
- shared library READMEs
- frontend package READMEs
- infrastructure READMEs
- example bundle / extension READMEs
- test READMEs
- agent checklists

Several of these files were added incrementally across earlier internal milestone releases. As a result, some documentation is now stale, duplicated, too terse, or uses an outdated phase model. The goal of this remediation plan is to create **one consistent reading and update workflow** so future contributors — human or AI — can safely refresh the docs without losing architectural intent.

---

## 2. Scope

This plan covers all files in the repository that are intended to guide contributors or operators, including:

- `README.md`
- `CONTRIBUTING.md`
- `SECURITY.md`
- `CHECKLIST_INDEX.md`
- every component `README.md`
- every `AGENT_CHECKLIST.md`
- selected index files under `docs/`
- example package subfolder READMEs

### Excluded from this pass

Do **not** rewrite these as part of the README remediation pass unless a clear broken link or severe contradiction is found:

- generated manifests
- migration files
- JSON/YAML contract artifacts
- release notes / manifests
- historical remediation checklists

Those can be referenced, but the remediation pass should focus on **navigability, correctness, and consistency of contributor-facing documentation**.

---

## 3. Documentation inventory (current release)

As of `v0.2.0`, the repo contains approximately the following documentation sets:

### A. Top-level governance docs
- `README.md`
- `CONTRIBUTING.md`
- `SECURITY.md`
- `CHECKLIST_INDEX.md`
- `ROADMAP.md` *(to be created/maintained as the phase source of truth)*

### B. Application READMEs and agent checklists
Under:
- `apps/core_api/`
- `apps/agent_api/`
- `apps/mcp_server/`
- `apps/knowledge_service/`
- `apps/worker/`
- `apps/edge_orchestrator/`
- `apps/ui_shell/`

### C. Shared library READMEs and agent checklists
Under:
- `libs/dibaso_common/`
- `libs/dibaso_ai_runtime/`
- `libs/dibaso_composition/`
- `libs/dibaso_examples/`
- `libs/dibaso_rust_bindings/`
- `libs/dibaso_testkit/`
- nested observability runtime docs

### D. Frontend package READMEs and agent checklists
Under:
- `packages/dibaso-grid/`
- `packages/dibaso-ui-renderer/`
- `packages/dibaso-ui-contracts/`
- `packages/dibaso-chat/`
- `packages/dibaso-formatting/`

### E. Infrastructure READMEs
Under:
- `infra/postgres/`
- `infra/postgres/initdb/`
- `infra/keycloak/`
- `infra/garage/`
- `infra/otel/`
- plus future observability stack dirs

### F. Example / extension READMEs
Under:
- `examples/customer_notes_extension/`
- `examples/customer_linkedin_extension/`
- `examples/customer_vendor_bank_accounts_extension/`
- `examples/customer_master_data_pack/`
- related `metadata/`, `sql/`, `ui/`, `mcp/`, `deployment/`, `tests/`, `security/`

### G. Testing and docs index READMEs
Under:
- `tests/`
- `tests/unit/`
- `tests/integration/`
- `tests/load/`
- `docs/architecture/`
- `docs/testing/`
- `docs/agents/`
- `docs/agents/checklists/`
- `docs/agents/examples/`

---

## 4. Core remediation goals

Every README/checklist should, by the end of this pass:

1. reflect the **current signed-off Phase 0 state**
2. align to the **current roadmap in `ROADMAP.md`**
3. clearly state whether it is written for:
   - humans
   - agents
   - both
4. clearly state:
   - what the component does
   - what it does **not** do
   - what depends on it
   - what depends on it *not* changing casually
5. include the minimum navigation context needed for a contributor to continue work safely
6. avoid stale “in progress / coming soon / placeholder” language unless it is intentionally marking a future stub
7. use consistent project terminology

---

## 5. Canonical wording rules

Use these canonical project terms consistently across all docs:

- **dibaso-core** = public framework repository
- **dibaso-erp** = private/proprietary ERP/business-logic repository
- **Core Composition Framework (CCF)** = extension/bundle planning + activation subsystem
- **Knowledge Plane** = document/email/content ingestion + retrieval layer
- **Collaboration Core** = comments / annotations / groups / notifications / inbox / push / realtime layer
- **Agent & Orchestration Plane** = LangGraph workflows, policy gates, HITL, lane queues
- **Deterministic Core** = business truth, metadata truth, security truth, persistence truth

### Terms to avoid or replace
- “core system” when the specific subsystem is actually `core_api`
- “future roadmap” if a dedicated `ROADMAP.md` entry exists
- “custom fields” if the mechanism is actually a metadata-driven extension
- “customer table” if the correct model is `party + role-specific profile`

---

## 6. Standard templates to enforce

### 6.1 Human-facing `README.md` template

Every component README should aim to include these sections (not necessarily with identical headings, but with the same content coverage):

1. **What this component is**
2. **Why it exists**
3. **What it owns**
4. **What it must not own**
5. **How it fits into the architecture**
6. **How to run/build/test it**
7. **Key contracts / APIs / schemas**
8. **Extension points**
9. **Security considerations**
10. **Current phase / maturity status**
11. **Links to deeper docs**

### 6.2 Agent-facing `AGENT_CHECKLIST.md` template

Every agent checklist should include:

1. **Read first**
2. **Safe changes**
3. **Unsafe / forbidden changes**
4. **Required tests**
5. **Required docs to update**
6. **Stop conditions**
7. **When to escalate to human review**

### 6.3 Example subfolder README template

For example extension folders (`metadata/`, `sql/`, `ui/`, `mcp/`, `deployment/`, `tests/`, `security/`), the README should answer:

- what kind of artifact lives here
- how it is consumed by the framework
- what is source-of-truth vs generated
- what must be updated together when the parent extension changes

---

## 7. Update order (strict)

Perform the README remediation in the following order.

### Pass 1 — Top-level source of truth
Update first:
1. `README.md`
2. `ROADMAP.md`
3. `CHECKLIST_INDEX.md`
4. `CONTRIBUTING.md`
5. `SECURITY.md`

Reason: all other docs should link upward to these.

### Pass 2 — Cross-cutting libraries
Update:
- `libs/dibaso_common/README.md`
- `libs/dibaso_ai_runtime/README.md`
- `libs/dibaso_composition/README.md`
- `libs/dibaso_examples/README.md`
- `libs/dibaso_testkit/README.md`
- `libs/dibaso_rust_bindings/README.md`
- nested observability README/checklist

Reason: these set the architectural language for the whole repo.

### Pass 3 — Backend apps
Update:
- `apps/core_api/README.md`
- `apps/agent_api/README.md`
- `apps/mcp_server/README.md`
- `apps/knowledge_service/README.md`
- `apps/worker/README.md`
- `apps/edge_orchestrator/README.md`

Then align all corresponding `AGENT_CHECKLIST.md` files.

### Pass 4 — Frontend app and packages
Update:
- `apps/ui_shell/README.md`
- frontend package READMEs and checklists
- `apps/ui_shell/tests/e2e/README.md`

Reason: the UI shell depends heavily on language established in core docs.

### Pass 5 — Infrastructure
Update:
- `infra/postgres/README.md`
- `infra/postgres/initdb/README.md`
- `infra/keycloak/README.md`
- `infra/garage/README.md`
- `infra/otel/README.md`
- any Prometheus/Grafana READMEs added later

### Pass 6 — Examples and bundles
Update all example package READMEs and subfolder READMEs so they align with:
- extension manifests
- composition framework
- signed-off Phase 0 and current roadmap

### Pass 7 — Tests and docs indexes
Update:
- `tests/README.md`
- `tests/unit/README.md`
- `tests/integration/README.md`
- `tests/load/README.md`
- `docs/architecture/README.md`
- `docs/testing/README.md`
- `docs/agents/*` indexes

---

## 8. Known issues to correct during the pass

### Root README
The current root `README.md` still contains an outdated roadmap block that shows:
- Phase 0 as “in progress”
- older phase names/order that no longer match the revised roadmap

This must be replaced with a **short summary** that points to `ROADMAP.md`.

### Historical Phase 0 docs
Files like:
- `docs/architecture/phase0_signoff_blockers.md`
- `PHASE0_REMEDIATION_CHECKLIST.txt`
- `docs/agents/checklists/phase0-remediation.yaml`

must be clearly labeled as:
- **historical remediation artifacts**
- not the current source of truth

### Placeholder or stub wording
Some READMEs still contain wording like:
- “placeholder”
- “coming soon”
- “future” without roadmap context

These must be rewritten to either:
- explicitly mark the component as a deliberate stub
- or be removed if the component is no longer a stub

### Very short package READMEs
Some package READMEs are only 4–5 lines long. Those should be expanded enough to cover:
- purpose
- ownership
- how to test/build
- relationship to the rest of the framework

---

## 9. Required outputs of the remediation pass

After the pass, produce:

1. updated README/checklist files
2. a doc summarizing what changed:
   - `docs/maintenance/README_REFRESH_CHANGELOG.md`
3. a final validation report:
   - number of files reviewed
   - number updated
   - unresolved docs debt
   - broken links found/fixed

---

## 10. Validation checklist

A README remediation pass is **not done** until all of the following are true:

- [ ] every top-level governance doc is aligned with the current roadmap
- [ ] no README says Phase 0 is still in progress
- [ ] no README contradicts `ROADMAP.md`
- [ ] all major components have both a README and, where appropriate, an `AGENT_CHECKLIST.md`
- [ ] all short/stub READMEs have either been expanded or explicitly marked as deliberate placeholders
- [ ] historical remediation docs are marked as historical
- [ ] broken relative links are fixed
- [ ] release/version references are consistent with `v0.2.0`

---

## 11. Agent stop conditions

Stop and escalate to human review if:

- a README contains architectural statements that conflict with implementation and you cannot resolve which one is correct
- a doc appears to be legal/compliance policy, not engineering guidance
- changing the wording would change external licensing, trademark, or support promises
- a component README implies ownership boundaries that conflict with code reality

---

## 12. Preferred style rules

- Prefer **short, concrete, technical prose** over marketing language in component READMEs.
- Keep the root README more narrative, but keep component docs operational.
- Use bullet lists sparingly; favor short sections with direct statements.
- Include examples only where they teach actual usage.
- Every README should answer:  
  **“If I change this component, what else must I read, test, or update?”**

---

## 13. Suggested next-step execution sequence

1. Create/refresh `ROADMAP.md`
2. Update root `README.md` to point to the roadmap
3. Mark Phase 0 historical docs as historical
4. Refresh cross-cutting library docs
5. Refresh backend app docs
6. Refresh frontend/package docs
7. Refresh infra docs
8. Refresh examples/tests/docs indexes
9. Produce remediation changelog/report

---

## 14. Success statement

The README remediation pass is successful when a new contributor — human or agent — can:

1. open the root README
2. find the correct roadmap
3. navigate to the right component README/checklist
4. understand what that component does and does not own
5. safely determine what files/tests/docs must change

without guessing, without relying on stale phase text, and without conflicting guidance.


---

## 13. Execution status

**Status:** first full README / AGENT_CHECKLIST refresh executed in `v0.2.2` on 2026-03-19; updated to `v0.2.3` baseline.

What this pass focused on:
- aligning root docs to the signed-off Phase 0 baseline and current roadmap
- expanding very short component READMEs so they describe purpose, responsibilities, usage, and boundaries
- refreshing component `AGENT_CHECKLIST.md` files to use a more consistent structure
- updating example package subfolder READMEs so artifacts are navigable for both humans and agents

What this pass did **not** do:
- rewrite generated manifests or migration files
- change runtime behavior
- change release-manifest semantics beyond version/date alignment

Future passes should now be smaller and incremental: update docs whenever code or architecture changes, rather than allowing a large stale-doc backlog to build up again.


## Relationship to Phase 1 sign-off
This README remediation plan keeps repository documentation readable and navigable. The current milestone-specific closure work for the public MVP is tracked separately in `docs/maintenance/PHASE1_SIGNOFF_PLAN.md`.
