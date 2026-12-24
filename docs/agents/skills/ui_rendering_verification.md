# Skill: UI Rendering Verification

**Scope:** UI / SvelteKit / CSS / AG Grid changes.

## Core Rules

- **NEVER declare a UI bug fixed without DOM/Pixel proof.** DB rows, API responses, or HTTP 200 checks do NOT count as UI evidence.
- **Forbidden phrases (untied to DOM):** "No rendering bug", "Looks fine", "Renders correctly", "All checks pass".

## Required Evidence

If testing rendering, you MUST present one of:
1. **Live DOM Selectors:** `count(...)` and `getBoundingClientRect().height > 0` directly on the `dibaso-ui-shell-1` container.
2. **Visual:** A screenshot confirming layout/CSS.
3. **Component render tests:** Run the component tests (happy-dom, and `svelte/server` in 3 files). (Partial evidence only: the app has no server render, so they do not prove the page in the browser.)

If you lack this environment, explicitly state: *"I have not observed the rendered DOM. Verification is incomplete."*

## Execution Protocol

1. Take user's UI bug report as truth.
2. Probe live DOM before DB/API logic.
3. Provide selector / screenshot output to the user.
4. Max 1 retry before changing method.
5. Recurring bugs require Playwright E2E DOM tests.

## Evidence matrix (plan 120 P11)

Map your claim type to the *minimum* evidence source that can justify
it. "Sufficient" means: the AI may declare verification complete after
producing this evidence; "Insufficient" means: must produce something
stronger before claiming verification.

| Claim type                                        | Sufficient evidence                                | Insufficient (do not accept) |
|---------------------------------------------------|----------------------------------------------------|------------------------------|
| Grid populated with ≥ N rows                      | Playwright `.ag-row` count assertion + screenshot  | API JSON row count; HTTP 200 |
| Shell renders mode toggle / dialog opens          | Playwright (`tests/e2e/ui/testids.spec.ts`)        | Component unit test only     |
| Specific column visible in grid header            | Playwright `[col-id="…"]` selector OR DOM probe    | View JSON column array       |
| Localised label appears (en/de)                   | Component render with `locale=` prop + body match  | i18n.ts unit-test only       |
| Dialog interactive failure renders error testid   | happy-dom mount + fetch stub + selector            | SSR render alone             |
| Empty-state copy renders                          | Playwright                                         | Backend `204 No Content`     |
| Hover/focus visual change                         | Playwright screenshot diff                         | CSS source review            |
| Auth-gated page redirects unauthenticated user    | Playwright with cleared cookies                    | Route registration check     |
| Form posts payload X on submit                    | Playwright form interaction + network mock         | Component code review        |

If your claim is not in the matrix, default to **Playwright + screenshot**.
Then propose the matrix row in a follow-up doc PR.
