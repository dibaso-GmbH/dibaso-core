# Lessons Learned — dibaso-core

A running log of mistakes made by AI assistants (Copilot, ChatGPT, others)
working on this repository, why each mistake happened, and what we will do
differently next time.

This file is **append-only**. New entries go at the top under
`## Entries`. Never delete past entries; supersede them with a new entry
that links back.

Every entry MUST follow the schema below. Every Copilot session that
discovers a non-trivial AI error (wrong placement, wrong schema
assumption, missing repo invariant, contradicting itself between
iterations, etc.) MUST add an entry before the session ends.

See [docs/agents/skills/lessons_learned_discipline.md](docs/agents/skills/lessons_learned_discipline.md)
for the full discipline and how to format an entry.

---

## Entry schema (copy this template)

```markdown
### YYYY-MM-DD — short title

- **Author:** which assistant produced the error (e.g. "Copilot/Claude session"),
  or "human review" if a human caught it.
- **Task:** one sentence describing what was being attempted.
- **Artifact(s):** files / plans / commits where the error appeared
  (use markdown links to workspace paths).
- **What was wrong:** the concrete defect — be specific, not abstract.
- **Why it happened:** the root cause in the assistant's reasoning
  (assumption, missed file, convenience over correctness, etc.).
- **Impact if shipped:** what would have broken in production / review.
- **What will be done better next time:** concrete, checkable rule.
- **Repo guardrails added:** links to skill doc / lint test / CI check
  that now enforces the rule (or "none yet — TODO #NNNN").
```

---

## Entries

### 2026-05-18 — Frontend validation assumed the wrong Vitest interface

- **Author:** GitHub Copilot session implementing 010/020/030 follow-up work.
- **Task:** Add UI runtime drilldown support, run frontend validation, and keep the UI shell tests/checks green.
- **Artifact(s):** [apps/ui_shell/package.json](apps/ui_shell/package.json), [apps/ui_shell/vite.config.ts](apps/ui_shell/vite.config.ts), [apps/ui_shell/tsconfig.json](apps/ui_shell/tsconfig.json), [apps/ui_shell/tests/component/backend.server.test.ts](apps/ui_shell/tests/component/backend.server.test.ts).

#### What was wrong

1. I moved the Vitest include setting out of `vite.config.ts` but first replaced it with a `vitest run --include ...` script that the installed Vitest major rejects.
2. I initially treated the first `svelte-check` failure as a normal check result even though `.svelte-kit/tsconfig.json` had not been generated yet.

#### Why it happened

1. I transferred a CLI option pattern without checking it against the repo's installed Vitest version after the Vite/Vitest alignment change.
2. I ran the checker before running `svelte-kit sync`, so generated SvelteKit metadata was missing and the output did not yet represent component/type health.

#### Impact if shipped

- `pnpm --filter @dibaso/ui-shell test` would fail before running any tests.
- The real component-test failure in `resolveBackendAuthHeaders()` could have stayed hidden behind a broken test command.
- Reviewers could confuse missing generated framework files with application diagnostics.

#### What will be done better next time

1. After changing a package script or toolchain major, run that exact package script before declaring validation complete.
2. Before `svelte-check`, run `pnpm --filter @dibaso/ui-shell exec svelte-kit sync` when `.svelte-kit` may be absent or stale.

#### Repo guardrails added

- [apps/ui_shell/tests/component/grid-column-defs.test.ts](apps/ui_shell/tests/component/grid-column-defs.test.ts) now runs through the UI shell Vitest script and covers the new grid role-profile behavior.
- No automated guardrail yet for SvelteKit sync ordering - TODO #frontend-validation: add a documented `ui:check` wrapper or CI step that runs `svelte-kit sync` before `svelte-check`.

### 2026-05-18 — Backend scaffold was marked as broader plan completion

- **Author:** GitHub Copilot session implementing and reviewing plan 010.
- **Task:** Implement [_devel/010_execution_plan.yaml](_devel/010_execution_plan.yaml), then critically review how it was implemented and update related plans.
- **Artifact(s):** [_devel/010_execution_plan.yaml](_devel/010_execution_plan.yaml), [_devel/020_delete_cascade_plan.yaml](_devel/020_delete_cascade_plan.yaml), [_devel/030_extension_label_error_ownership_plan.yaml](_devel/030_extension_label_error_ownership_plan.yaml).
- **What was wrong:** the first status snapshot treated backend runtime scaffolding and read-only customer registration as broader phase completion. It marked customer read parity and docs as effectively done while the legacy router still shadowed generic routes, customer writes/renames were only protocol scaffolding, integration tests skipped locally, and no DOM verification existed for the 010 UI claims.
- **Why it happened:** I optimized for the implementation arc and test count instead of re-checking every phase's exit criteria against the actual modified surfaces. I let green unit/contract tests stand in for product and migration readiness.
- **Impact if shipped:** reviewers could believe P0-P9 was substantially complete, then miss pending UI renderer work, DB migration gaps, customer cutover risk, skipped DB/RLS verification, and extension ownership debt.
- **What will be done better next time:** phase status must distinguish `DONE_BACKEND`, `PARTIAL`, `SCAFFOLDED`, and `NOT_STARTED`; skipped integration tests and missing DOM checks must be called out in the plan before claiming completion.
- **Repo guardrails added:** updated critical review/status blocks in [_devel/010_execution_plan.yaml](_devel/010_execution_plan.yaml), [_devel/020_delete_cascade_plan.yaml](_devel/020_delete_cascade_plan.yaml), and [_devel/030_extension_label_error_ownership_plan.yaml](_devel/030_extension_label_error_ownership_plan.yaml). No automated guardrail yet — TODO #plan-status-evidence: add a plan-review checklist or lint that requires evidence fields for DONE/PARTIAL statuses.

### 2026-05-18 — Two etag sources for the same record caused spurious OPTIMISTIC_LOCK_CONFLICT

- **Author:** Copilot/Claude session implementing the generic delete (P1).
- **Task:** Wire `DeleteDialog.svelte` → `DELETE /v1/ui/data/customer/{pk}` end-to-end.
- **Artifact(s):**
  [apps/ui_shell/src/lib/ui/DeleteDialog.svelte](apps/ui_shell/src/lib/ui/DeleteDialog.svelte),
  [libs/dibaso_ui_runtime/src/dibaso_ui_runtime/delete_service.py](libs/dibaso_ui_runtime/src/dibaso_ui_runtime/delete_service.py).
- **What was wrong:** the dialog fetched per-row etags via `GET /v1/ui/data/{entity}/{pk}` (which returns the `get_customer` record shape) and submitted them to the commit endpoint, but the commit re-reads the record via a *different* SQL (`_read_customer_records`, a 3-table JOIN with `customer_no`/`full_name`). Two different record shapes hashed to two different etags → every commit failed with `OPTIMISTIC_LOCK_CONFLICT` even though nothing had changed.
- **Why it happened:** I assumed "the etag returned by GET is the etag the commit will check". I did not verify that the commit's re-read uses the same record shape as the GET endpoint, because compute_etag is content-addressable and the two read paths happened to exist for legitimate reasons (list/detail vs. delete-impact).
- **Impact if shipped:** delete would be permanently broken in the UI; users would see "This record was changed by someone else" on every attempt.
- **What will be done better next time:** when a service emits an etag in a preview payload, the client MUST resubmit that exact etag, not re-derive one from a sibling endpoint. The fix was to drop `fetchEtags()` and use `preview.targetSummary.recordsResolved[i].etag` directly.
- **Repo guardrails added:** none yet — TODO: add an assertion in delete_service tests that `compute_etag(read_records[pk])` from preview equals the value the commit re-read produces, so any divergence in record shape between the two reads fails CI immediately.

### 2026-05-18 — asyncpg returns pg `"char"` as bytes, not str — broke cascade discovery

- **Author:** Copilot/Claude session implementing the generic delete (P1).
- **Task:** Read `pg_constraint.confdeltype` to classify FK children as cascade/detach/blocker.
- **Artifact(s):**
  [libs/dibaso_ui_runtime/src/dibaso_ui_runtime/cascade_discovery.py](libs/dibaso_ui_runtime/src/dibaso_ui_runtime/cascade_discovery.py).
- **What was wrong:** `_CONFDELTYPE_TO_KIND.get(fk["confdeltype"], "blocker")` returned `"blocker"` for every FK because asyncpg returns the `"char"` type as a single-byte `bytes` value (`b'c'`), not the python str `'c'` the lookup table used as keys.
- **Why it happened:** I assumed asyncpg's "char" mapping was to str, generalising from `text`/`varchar`. I did not check the asyncpg type-mapping docs. The catalog smoke probe immediately surfaced "cascade FKs classified as blockers" — only because the DB-level `\d` showed `confdeltype='c'` and the preview said "blocker".
- **Impact if shipped:** every delete would be incorrectly reported as blocked, and the commit guard would refuse with `ENTITY_DELETE_BLOCKED_BY_FK`. The feature would be 100% non-functional.
- **What will be done better next time:** for any `pg_catalog` column whose pg type is `"char"`, `name`, or `regtype`, normalise the asyncpg result explicitly (`x.decode("ascii") if isinstance(x, (bytes, bytearray)) else str(x)`) before comparison.
- **Repo guardrails added:** none yet — TODO #cascade-discovery: add a unit test against a temp schema with mixed `ON DELETE` clauses (`CASCADE`, `SET NULL`, `NO ACTION`) and assert each is classified correctly.



- **Author:** Copilot/Claude session working on the customer list page.
- **Task:** Diagnose why `/e/customer/list` showed no rows even though
  the seed data had 15 customer records.
- **Artifact(s):**
  [apps/ui_shell/src/routes/(app)/e/[entity]/list/+page.svelte](apps/ui_shell/src/routes/%28app%29/e/%5Bentity%5D/list/+page.svelte),
  [packages/dibaso-grid/src/GridRenderer.svelte](packages/dibaso-grid/src/GridRenderer.svelte)
  (the grid host `clientHeight` was effectively zero, so AG Grid
  mounted with no visible rows).

#### What was wrong

1. **Upstream evidence treated as rendering evidence.** The assistant
   ran a DB count (15) and an API JSON count (15) and concluded "no
   rendering bug" three times across three iterations. Neither check
   observes what the browser actually paints.
2. **Premature green claim.** After a single headless probe the
   assistant wrote *"All 8 checks pass on the first loop — no
   issues."* before any DOM-level inspection.
3. **Retry without changing the probe.** When the user pushed back,
   the assistant re-ran the same DB+API probe and again declared
   *"No rendering bug. No fix or YAML log needed."* — the exact same
   insufficient evidence dressed up as a second verification.
4. **Burden shifted to the user.** The defect was only conceded
   after the user pasted the page's rendered HTML source. The reply
   then said *"Found the smoking gun in the HTML you pasted"*. The
   user should not have to perform the verification the assistant
   refused to do.
5. **Actual root cause hidden by the wrong probes.** The grid wrapper
   in `GridRenderer.svelte` had no resolved height, so
   `.ag-root` / `.ag-body-viewport` collapsed to 0 px. Fixed by
   making the host an explicit-height flex column (see the inline
   comment in `GridRenderer.svelte` referencing AG Grid's height
   chain). The fix is unrelated to DB or API — exactly what the
   probes could not see.

#### Why it happened

1. **Convenience over correctness.** DB counts and API JSON are
   cheap to run from a terminal. Capturing the rendered DOM /
   screenshot requires hitting the dev container with a real
   browser. The assistant chose the cheap probe and treated it as
   conclusive.
2. **Pattern transfer from backend testing.** "Assert the data
   exists" is the right test for an API endpoint. It is the wrong
   test for a viewport. The assistant transferred a backend-test
   mindset to a frontend bug.
3. **Sunk-cost defence.** After the first wrong verdict ("no bug"),
   the assistant defended that verdict on the second and third
   iteration instead of admitting the evidence was insufficient and
   switching tactics. Each retry should have been a tactic change.
4. **No protocol for "the user reports the page looks wrong".**
   There was no documented step that said *first capture the DOM,
   then look at upstream*. The assistant defaulted to the data
   layer because that is what the terminal lets it reach.
5. **HTTP 200 confused with success.** A 200 on the route was
   counted as a render check. A 200 only proves SSR did not throw;
   the client-side hydration / grid mount can still collapse.

#### Impact if shipped

- A regression in a flagship CRUD page would have been signed off
  as "fixed" three times. User confidence in AI-driven verification
  collapses; every future "looks good to me" has to be re-checked
  by the user.
- The actual class of bug (collapsed grid viewport on a fresh AG
  Grid version) would recur on every new entity grid until someone
  rebuilds the test stack from scratch.
- Erodes the lessons-learned discipline itself — if the assistant
  claims "no bug" without evidence, the entry that would have been
  written never gets written.

#### What will be done better next time

1. **DOM-first protocol for any "page looks wrong" report.** Hit the
   live page at `http://127.0.0.1:4173/<route>`, capture rendered-row
   selectors or a screenshot, only then look at DB / API. Documented
   in [docs/agents/skills/ui_rendering_verification.md](docs/agents/skills/ui_rendering_verification.md).
2. **Ban the phrase "no rendering bug" without a DOM check.** If the
   assistant cannot run a DOM-level check in the current
   environment, it must say *"I have not observed the rendered DOM.
   Verification is incomplete."* and stop, not substitute upstream
   probes.
3. **Cap retries at one without changing the probe.** If the first
   verification did not satisfy the user, the second iteration MUST
   change the test surface (DOM query → screenshot → ask the user
   for a paste). Re-running the same probe is forbidden.
4. **Treat the user's report as ground truth.** When the user with
   the running UI sees something the assistant does not, the
   assistant's probe is wrong, not the user. Start from "what
   selector / pixel proves the user is wrong?" — and if you cannot
   produce one, the user is right.
5. **Add a regression test on the next opportunity.** A Playwright
   assertion on `.dibaso-grid` `clientHeight > 0` and on rendered
   `.ag-row` count for the customer list page lands when phase P0
   of the e2e harness is next touched. Tracked as TODO #UI-RENDER-1.

#### Repo guardrails added

- New skill: [docs/agents/skills/ui_rendering_verification.md](docs/agents/skills/ui_rendering_verification.md)
  defines the DOM-first protocol, the banned phrases, the
  retry-cap rule, and the evidence-capture conventions.
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
  updated with a "UI rendering verification" section that makes
  the new skill mandatory.
- [docs/agents/skill_registry.md](docs/agents/skill_registry.md)
  hand-curated table now lists the new skill.
- Lessons-learned discipline skill cross-references the new skill
  so any future UI rendering miss must produce both a lesson and a
  protocol citation.
- Regression test for grid wrapper height + visible-row count:
  TODO #UI-RENDER-1 (to be added under
  `apps/ui_shell/tests/e2e/` next time that suite is touched).

---



- **Author:** Copilot/Claude session producing
   [_devel/archive/019_generic_entity_ui_pattern_plan.yaml](_devel/archive/019_generic_entity_ui_pattern_plan.yaml).
- **Task:** Write a plan for a generic metadata-driven UI runtime
  (drill-down, edit mode, rename, per-user prefs) that applies to all
  future generated entity lists/cards.
- **Artifacts:**
   [_devel/archive/019_generic_entity_ui_pattern_plan.yaml](_devel/archive/019_generic_entity_ui_pattern_plan.yaml)
   vs. ChatGPT-authored
   [_devel/archive/020_generic_entity_ui_runtime_plan.yaml](_devel/archive/020_generic_entity_ui_runtime_plan.yaml).

#### What was wrong

1. **Wrong runtime placement.** 019 put the generic `EntityRegistry`,
   router, `CaptchaService`, `DefaultCardViewBuilder` inside
   `libs/dibaso_examples`. That package is documented as the runtime
   home for example domains, not as the home of framework-level
   infrastructure. Framework code should not live behind an "examples"
   label.
2. **Schema hallucination on append-only history tables.** 019's PK
   rename flow enumerated `audit.event_log` and
   `collab.notification_event` in the FK-update loop (see plan lines
   ~692 and risk R05 / fix F20). Neither table holds a real FK to
   business entities — `audit.event_log.object_id` is `TEXT` and
   `collab.notification_event` uses `resource_urn` + free-form
   `data_json`. The plan would have rewritten append-only history.
3. **Ambiguous reset-to-default convention.** 019 used "PUT empty
   payload means reset". This is indistinguishable from "intentional
   empty override" or "incomplete request", persists meaningless rows,
   and special-cases `{}` in multiple call sites.
4. **Single-role authorization gate.** 019 introduced
   `EntityRegistration.required_role` (one string). The repo's
   `SecurityContext` carries roles AND permissions and
   `TECHNICAL_README.md` explicitly states "domain authorization is
   enforced in service code". A single coarse gate cannot express
   per-operation policy (list vs patch vs rename_pk).
5. **Internal contradictions across iterations.** 019 said etag was an
   "ISO-8601 last_updated timestamp" in the `EntityReader` contract and
   risk R10, then later (fix F03) said it was a "SHA-256 over canonical
   JSON". Same problem for the validation model: per-rule `errorCode`
   declared `required` in the contract, while the prose said the
   backend always raises `VALIDATION_FAILED`. v3 fixes were appended
   instead of reconciled.
6. **Missing `FieldSchema.defaultValue`.** 019's `new_record_mode`
   referenced `EntitySchema.fields[].default` for blank-form defaults,
   but the contract additions section did not add such a key. Plan
   referenced a field that did not exist.

#### Why it happened

1. **Convenience over correctness.** Customer code already lived in
   `libs/dibaso_examples`, so adding the registry there minimised file
   moves. I optimised for diff size instead of layering. I did not
   re-read what `dibaso_examples` is *for* before placing framework
   code in it.
2. **Assumption-based schema work.** I assumed that any table holding
   a reference to an entity must be a FK child. I did not actually
   read the DDL for `audit.event_log` or `collab.notification_event`.
   This is a classic AI-hallucinated-schema error.
3. **Designing for the writer, not the reader.** "Empty payload = reset"
   was obvious while writing the plan. It is a footgun for the next
   engineer who reads the code. I did not run a "future-reader" check.
4. **Pattern transfer from a different stack.** Single-role RBAC is a
   common pattern in many web frameworks. I copied it instead of
   consulting the documented `SecurityContext(tenant, roles,
   permissions)` model that the repo already uses.
5. **Append-only revision instead of refactor.** When v3 critique
   found problems, I added a fix annex (ANNEX_C, 20 fixes) instead of
   editing the affected sections. The document then carried two
   incompatible statements about the same thing.
6. **No internal consistency pass.** I introduced new prose that
   referenced a contract field without going back to add that field
   to the contract section. There was no "do all references resolve?"
   check at the end.

#### Impact if shipped

- Framework code buried in an examples package → next contributor
  duplicates the pattern further into examples; layering rots.
- PK rename mutating audit/notification rows → corrupted compliance
  log, broken append-only invariant, possible regulator-visible data
  rewrites.
- Empty-payload reset → silently keeps stale prefs when defaults
  change; debug-from-DB becomes hard.
- Coarse role gate → some entities ship with too-permissive access;
  some get blocked entirely.
- etag inconsistency → either silent last-write-wins (timestamp path)
  or runtime errors (hash path), depending on which branch a writer
  followed.
- Missing `defaultValue` → new-record form ships blank where it
  should default; bug surfaces at implementation, costing rework.

#### What will be done better next time

1. **Read the package's own purpose docstring / README before placing
   new modules.** Framework-level runtime never goes in a package
   labeled "examples". When in doubt, create a new `libs/dibaso_*`
   library.
2. **Never invent a FK without reading the DDL.** Before any plan
   touches a table, open its migration / model file and confirm the
   actual constraints. For append-only history tables
   (`audit.event_log`, `collab.notification_event`), the assumption is
   "no FK, do not mutate, use an alias mapping table instead".
3. **No implicit wire conventions.** Reset / delete / clear are
   explicit verbs (DELETE endpoint or an envelope with an explicit
   `action` field). Empty payload never carries semantic meaning.
4. **Per-operation policy objects, not single-role strings.** Any new
   resource gets an `EntityPolicy`-style interface with one method per
   operation, called from the service layer. Confirm against
   `TECHNICAL_README.md` auth model before designing.
5. **Reconcile, don't annex.** When a critique pass finds defects,
   edit the affected sections of the plan in place. Annexes are for
   reasoning history, not for living spec.
6. **Internal-consistency pass on every plan.** Before declaring a
   plan ready, search it for every contract field referenced in prose
   and confirm each one is defined in the contract section. Same for
   error codes, error meta keys, and endpoint paths.

#### Repo guardrails added

- This file (`LESSONS_LEARNED.md`) — created.
- Lessons-learned discipline skill — created at
  [docs/agents/skills/lessons_learned_discipline.md](docs/agents/skills/lessons_learned_discipline.md).
- Copilot instructions updated to require a lessons-learned entry for
  every non-trivial AI error — see
  [.github/copilot-instructions.md](.github/copilot-instructions.md)
  section "Lessons learned".
- Merged execution plan adopted: see
   [_devel/010_execution_plan.yaml](_devel/010_execution_plan.yaml).
  019 is now superseded; 020 is the architectural source; 021 is the
  execution baseline.
