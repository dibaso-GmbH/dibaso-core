# docs/development

**Audience:** humans and AI agents
**Last reviewed:** 2026-04-15

## Purpose

This directory contains development-focused documentation: guides, references, and setup instructions for contributors working on the framework.

## Current contents

| File | Status | Description |
|------|--------|-------------|
| `address_hash_migration.md` | Current | Address hash migration strategy for phonetic/dedup columns. |
| `collaboration_local_dev.md` | Current | Local development guide for the Collaboration Foundation: DB setup, test commands, SSE/push testing. |
| `error-handling-rules.md` | Current | Error handling specification: `AppError`, error codes, naming conventions, HTTP status mapping. |
| `external_services_local_dev.md` | Current | Local development guide for external service boundaries and mocks. |
| `GITHUB_ACTIONS_DEVOPS_HOWTO.md` | Current | Manual GitHub settings guide: rulesets, required checks, environments, Dependabot, CodeQL, CODEOWNERS. |
| `local_dev_modes.md` | Current | Documents both local development modes (dev-fast and dev-secure) with prerequisites and setup. |
| `localisation.md` | Current | Localisation (i18n/L10n): locale registry, formatters, error message translations (`en.json` + `de.json`). |
| `lockfiles.md` | Current | Documents the lockfile strategy and validation requirements for `uv.lock` and `pnpm-lock.yaml`. |
| `realtime_delivery.md` | Current | SSE and Web Push delivery conventions, transport matrix, event shape, secure-context requirements. |

## Which docs are current vs historical

All files in this directory are currently active. If a document becomes outdated or is superseded, it should be marked with a historical banner or moved to `docs/_archive/development/`.

See `docs/_archive/README.md` for the archive convention.

## Related docs

- [CONTRIBUTING.md](../../CONTRIBUTING.md)
- [scripts/README.md](../../scripts/README.md)
- [README_INDEX.md](../../README_INDEX.md)
