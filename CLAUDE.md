# CLAUDE.md — dibaso-core

All agent rules live in `AGENTS.md`, shared with GitHub Copilot and every other agent. Claude Code reads `AGENTS.md` only through this import, so keep the next line:

@AGENTS.md

## Claude Code specifics
- Path-scoped rules in `.github/instructions/*.instructions.md` are **not** auto-loaded by Claude Code. Before editing files that match the table in `AGENTS.md`, read the matching instruction file.
- Where a rule or skill says "Copilot session", read it as "Claude session".
- Do not add rules here. Edit `AGENTS.md` (shared) or the matching `.github/instructions/` file so both agents stay in sync.
