# Copilot Instructions — dibaso-core

These instructions apply automatically to all Copilot interactions in this repository.

**All rules live in [`AGENTS.md`](../AGENTS.md)** (shared with Claude Code and other agents; Copilot loads it automatically). If your Copilot surface did not load it, read `AGENTS.md` before doing anything else. Its Hard Rules (plan first, `AGENT_TEST_MODE`, incremental edits, anti-looping, UI honesty) apply to Copilot chat and agent mode exactly as to Claude.

Path-scoped rules in `.github/instructions/*.instructions.md` load automatically for matching files (`applyTo`).

## 0. MOST IMPORTANT — No GitHub delete actions, ever
*(Repeated from `AGENTS.md` on purpose.)* **No GitHub DELETE action is allowed under any circumstance.** Never delete repositories, branches, tags, releases, rulesets/branch protection, workflows, workflow runs, artifacts, caches, environments, secrets/variables, deploy keys, webhooks, issues, PRs, comments, reviews, labels or teams — not via `gh api -X DELETE`, `gh <resource> delete`, `git push --delete` / `git push origin :<ref>`, nor `git push --force` / `--force-with-lease`. If a task seems to need a deletion, stop and ask the user to do it themselves.
