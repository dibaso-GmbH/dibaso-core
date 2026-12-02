---
applyTo: "apps/ui_shell/**,packages/**"
---
# UI rendering verification

- A UI bug is a **pixel / DOM** bug. Postgres or API row counts and HTTP 200 do **not** prove rendering. Never say "no rendering bug", "looks fine" or "renders correctly" without the rendered DOM or a screenshot.
- Probing the live app is execution and follows `AGENT_TEST_MODE`. When allowed and the user reports a UI issue (empty grid, missing column, wrong layout, blank page): open `http://127.0.0.1:4173/<route>` and capture a DOM assertion (e.g. `.ag-center-cols-container .ag-row` count, `.dibaso-grid` `clientHeight > 0`) or a screenshot **before** looking at the data layer.
- If you cannot or may not check the DOM, say *"I have not observed the rendered DOM. Verification is incomplete."* and stop; never substitute upstream evidence.
- One retry at most; the second attempt MUST change the probe (DOM query → screenshot → ask the user). Re-running the same DB/API probe and re-declaring "fixed" is forbidden (logged in [LESSONS_LEARNED.md](../../LESSONS_LEARNED.md)).
- Protocol, banned phrases, evidence capture: [docs/agents/skills/ui_rendering_verification.md](../../docs/agents/skills/ui_rendering_verification.md).
