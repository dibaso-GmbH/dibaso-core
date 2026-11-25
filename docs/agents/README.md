# docs/agents

**Audience:** AI agents and humans supervising agent-driven changes  
**Last reviewed:** 2026-05-28

## Purpose
This directory contains the guidance programming agents need to extend or modify the framework safely.

## Start here
- `AGENTS.md` (repo root): all shared agent rules, loaded by Claude Code and Copilot
- `docs/agents/COMMANDS.md` and `docs/agents/PLATFORM.md`
- `docs/agents/checklists/README.md`
- `docs/agents/examples/README.md`
- `docs/agents/extension_playbook.md`
- `docs/agents/skill_registry.md`

## What lives here
- machine-readable checklists
- prompt examples
- extension/bundle guidance
- skill registry documentation and generation checklist

## Cross-cutting rules (all agents must follow)
- **Error handling:** `AppError("ERROR_CODE")` — never `HTTPException`. Codes in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** `dibaso_common.locale.formatters` for user-facing output. See `docs/development/localisation.md`.
- **Security:** No `eval()`/`exec()`. Notifications via `collab.notification_event` only.
- **CI:** PRs must pass all required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`.

## Rule
If an agent is going to change a component, it must also read:
- that component's `README.md`
- that component's `AGENT_CHECKLIST.md`

## Related docs
- `AGENT_CHECKLIST_INDEX.md`
- `ROADMAP.md`
- `CONTRIBUTING.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`

## Current milestone
See `ROADMAP.md` for the current active phase and scope.
