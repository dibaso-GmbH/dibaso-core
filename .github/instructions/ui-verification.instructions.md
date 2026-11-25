---
applyTo: "apps/ui_shell/**,packages/**"
---
# UI rendering verification

- A UI bug is a **pixel / DOM** bug. Counting rows in Postgres or in the API JSON response, or getting HTTP 200 on the route, does **not** prove the page rendered. Do not declare "no rendering bug", "looks fine", or "renders correctly" without observing the rendered DOM or a screenshot.
- Probing the live app is execution and follows `AGENT_TEST_MODE` (Hard Rule 2). When verification is allowed and the user reports a UI issue (empty grid, missing column, wrong layout, blank page): hit the live page at `http://127.0.0.1:4173/<route>`, capture a DOM-level assertion (e.g. `.ag-center-cols-container .ag-row` count, `.dibaso-grid` `clientHeight > 0`) or a screenshot **before** looking at the data layer.
- If you cannot (or may not) run a DOM-level check, say *"I have not observed the rendered DOM. Verification is incomplete."* and stop. Do not substitute upstream evidence.
- Cap retries at one. If the first verification did not satisfy the user, the second iteration MUST change the probe (DOM query → screenshot → ask the user). Re-running the same DB/API probe and re-declaring fixed is forbidden — this exact failure has happened and is logged in [LESSONS_LEARNED.md](../../LESSONS_LEARNED.md).
- Full protocol, banned phrases and evidence-capture conventions: [docs/agents/skills/ui_rendering_verification.md](../../docs/agents/skills/ui_rendering_verification.md).
