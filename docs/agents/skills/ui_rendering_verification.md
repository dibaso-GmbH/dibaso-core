# Skill — UI Rendering Verification

## Purpose

Stop the AI from declaring a UI fix "verified" using upstream evidence
(DB row counts, API JSON, HTTP 200, smoke probes). A UI bug is a
**pixel / DOM** bug. It can only be falsified by looking at what the
browser actually rendered.

This skill exists because of a documented multi-loop failure: an
assistant claimed three times that the customer list page was fine
based on DB=15 and API=15 — the page actually rendered with zero
visible rows because the AG Grid host had a collapsed height. The bug
was only conceded after the user pasted the rendered HTML source.
See `LESSONS_LEARNED.md` entry **2026-05-18 — UI rendering bug
declared "fixed" three times without inspecting the DOM**.

This skill applies whenever a session touches anything that runs in a
browser: SvelteKit routes under `apps/ui_shell/`, components in
`packages/dibaso-grid/`, `packages/dibaso-ui-renderer/`, AG Grid
configuration, CSS, theming, layout, drill-down, edit/view mode,
column visibility, the multi-select column, dialogs.

## The forbidden conclusion

The following sentences are BANNED until a DOM-level check has passed:

- "No rendering bug."
- "Looks fine."
- "The page renders correctly."
- "All checks pass — no issues."
- "DB has N rows and API returns N rows, so the page is fine."

If you have not observed the rendered DOM or a screenshot, you have
not verified rendering. Say so explicitly: *"I have not observed the
rendered DOM. Verification is incomplete."*

## What does NOT count as rendering evidence

The following are necessary preconditions but **never** sufficient:

1. Row count in Postgres.
2. JSON payload returned by the backend API (`/v1/ui/data/.../list`).
3. HTTP 200 on the page route.
4. SSR HTML containing the data (data in markup ≠ data on screen —
   the grid viewport can still be 0 px tall).
5. A "headless probe" that only fetches the URL and grep's the
   response body.
6. Unit tests of `buildColumnDefs` or any other pure function.
7. A green Playwright test that only checks navigation
   (`expect(page).toHaveURL(...)`) without asserting on rendered rows.

A DB query of `1=1` and an API echo prove the data exists. Neither
proves a human can see the data.

## What DOES count as rendering evidence

At least one of the following, captured live against the running
`dibaso-ui-shell-1` container on `http://127.0.0.1:4173`:

1. **Visible-row DOM assertion** (preferred for grids):
   - Selector for AG Grid: `.ag-center-cols-container .ag-row`
     (or `[role="row"]` excluding the header).
   - Assert: `count >= expected_count` AND each row's
     `getBoundingClientRect().height > 0`.
   - Also assert grid wrapper height > 0:
     `document.querySelector('.dibaso-grid').clientHeight > 0`.
2. **Pixel screenshot** saved to disk and inspected.
   Useful when the bug is CSS / theme / layout.
   Path convention: `tmp/ui-evidence/<yyyy-mm-dd>-<slug>.png`.
3. **`document.body.innerText`** captured and checked for the
   expected business values (e.g. a specific party_id, a specific
   customer name from the seed data).
4. **Computed style** of the suspect container when the bug is a
   sizing/layout problem (`getComputedStyle(el).height`).

If none of the four are available in the current environment, the
correct action is to say so and stop, NOT to substitute upstream
evidence.

### Browser-free evidence sources (added 2026-05-28)

When a real browser/container is not available (e.g. CI lane where
`dibaso-ui-shell-1` is not running, agent sandbox without chromium),
the following count as **partial** DOM evidence — sufficient for the
specific claim type listed, and only that:

5. **Svelte 5 SSR render** via the official `svelte/server` `render()`
   API. The returned `body` is a real HTML string from the
   component's server-rendering pass. Counting `data-testid` hooks in
   that string is direct DOM observation, NOT an upstream substitute.
   Reference suite:
   [`apps/ui_shell/tests/component/ssr-smoke.test.ts`](../../../apps/ui_shell/tests/component/ssr-smoke.test.ts).
   Runner: `cd apps/ui_shell && ./node_modules/.bin/vitest run tests/component`.
   * **Covers:** structural claims (testid presence, slot rendering,
     conditional branches that depend on `$props`/`$state` initial
     values, fallback i18n bundle).
   * **Does NOT cover:** `$effect` side-effects, fetch calls, dialog
     state transitions after user input, AG-Grid row population
     (AG-Grid is client-only).
6. **Curl + HTMLParser probe** against a live SvelteKit shell:
   [`scripts/check_ui_dom.py`](../../../scripts/check_ui_dom.py).
   Walks the HTML returned by the running stack and asserts
   `data-testid` attribute counts on real DOM nodes.
   * **Covers:** SSR shell structure (page header, navigation, action
     buttons, mode toggles) is present in the byte stream the browser
     receives.
   * **Does NOT cover:** anything that requires JS hydration,
     including grid data, fetched lists, $effect-driven state.

For client-only claims (grid populated with N rows, dialog opens on
click, dirty-state warning fires), Playwright at
[`tests/e2e/ui/`](../../../tests/e2e/ui/) remains the only honest
evidence source.

## Mandatory protocol for "the user reports the page looks wrong"

When the user reports a UI rendering issue, follow this protocol in
order. Do not skip steps.

1. **Read the user's report literally.** If they say "the grid is
   empty", treat that as the ground truth until DOM evidence proves
   otherwise. Do not pre-emptively explain why the bug "cannot
   happen".
2. **Reproduce against the live UI.** Hit
   `http://127.0.0.1:4173/<route>` from inside the dev environment
   (the same container the user sees). DB/API checks come AFTER, not
   before, the DOM check.
3. **Capture rendering evidence** per the list above. Save the
   evidence path (screenshot file or selector output) in the reply
   so the user can audit it.
4. **Only then** compare against the data layer. If DB says 15 and
   DOM shows 0 visible rows, the bug is in the renderer chain (CSS,
   theme, grid host height, column defs, data binding, hydration).
5. **State your confidence honestly.** "I observed N rendered rows
   in the DOM via selector X" is verifiable. "Looks fine" is not.
6. **Cap retries at one.** If your first fix does not eliminate the
   defect, do NOT re-run the same insufficient probe and claim
   fixed-again. Switch tactics: read more of the rendered DOM,
   change the test surface, ask the user for a paste/screenshot
   rather than burning trust by claiming green a second time.

## Anti-pattern catalogue

The following AI behaviours are the recurring failure modes this
skill exists to prevent. Each one was actually observed in this
repo. Do NOT do them.

- **Upstream substitution.** Counting rows in Postgres and the API
  JSON, then concluding the page renders. The most common failure.
- **Premature green.** "All N checks pass on the first loop — no
  issues." said before any DOM-level check ran.
- **Retry without changing the probe.** Re-running the same DB+API
  probe across iterations and re-declaring "no bug".
- **HTTP 200 = success.** A 200 with a broken viewport is still
  broken; the response code only proves the route is wired.
- **Cache / SSR hand-wave.** "Probably stale cache, try a hard
  reload." This shifts the burden to the user instead of capturing
  what was on screen at the moment they reported it.
- **Dismissing the user.** "I cannot reproduce → no bug." If a user
  with the running UI sees something the assistant does not, the
  assistant's probe is wrong, not the user.

## Wiring: when to escalate to a screenshot test

If a UI bug recurs, fixing it MUST include adding a Playwright /
component test that asserts on rendered DOM (not on data). Examples:

- A regression test for the AG Grid wrapper height (asserts
  `.dibaso-grid` `clientHeight > 0` and `>= 1` row in
  `.ag-center-cols-container`).
- A regression test for the multi-select column being present
  (asserts a `[col-id="__select"]` cell exists).

Place these under `apps/ui_shell/tests/e2e/` and reference them from
the lessons-learned entry that motivated them.

## Definition of done for any UI change

A UI change is NOT done unless:

1. Live page loaded against `dibaso-ui-shell-1` at `:4173`.
2. DOM-level assertion run and reported.
3. Screenshot saved if the change was visual (CSS, layout, theme,
   new column, dialog).
4. If a defect was previously claimed fixed and was not, a regression
   test is added.
5. A note in the reply names the evidence file or selector output.

## Cross-references

- [LESSONS_LEARNED.md](../../../LESSONS_LEARNED.md) — entry that
  motivated this skill.
- [docs/agents/skills/lessons_learned_discipline.md](lessons_learned_discipline.md)
  — sibling skill that requires logging every failure of this kind.
- [.github/copilot-instructions.md](../../../.github/copilot-instructions.md)
  — "UI rendering verification" section makes this skill mandatory.
- [docs/agents/skill_registry.md](../skill_registry.md) — lists this
  skill in the hand-curated table.

## Evidence matrix (plan 120 P11)

Map your claim type to the *minimum* evidence source that can justify
it. "Sufficient" means: the AI may declare verification complete after
producing this evidence; "Insufficient" means: must produce something
stronger before claiming verification.

| Claim type                                        | Sufficient evidence                                | Insufficient (do not accept) |
|---------------------------------------------------|----------------------------------------------------|------------------------------|
| Grid populated with ≥ N rows                      | Playwright `.ag-row` count assertion + screenshot  | API JSON row count; HTTP 200 |
| Shell renders mode toggle / dialog opens          | SSR DOM probe (curl + selector) **or** Playwright  | Component unit test only     |
| Specific column visible in grid header            | Playwright `[col-id="…"]` selector OR DOM probe    | View JSON column array       |
| Localised label appears (en/de)                   | SSR-render test with `locale=` prop + body match   | i18n.ts unit-test only       |
| Dialog interactive failure renders error testid   | happy-dom mount + fetch stub + selector            | SSR render alone             |
| Empty-state copy renders                          | curl + HTMLParser probe OR Playwright              | Backend `204 No Content`     |
| Hover/focus visual change                         | Playwright screenshot diff                         | CSS source review            |
| Auth-gated page redirects unauthenticated user    | Playwright with cleared cookies                    | Route registration check     |
| Form posts payload X on submit                    | Playwright form interaction + network mock         | Component code review        |

If your claim is not in the matrix, default to **Playwright + screenshot**.
Then propose the matrix row in a follow-up doc PR.
