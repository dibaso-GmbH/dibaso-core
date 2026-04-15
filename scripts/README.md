# scripts

**Audience:** operators, developers, and AI agents  
**Last reviewed:** 2026-04-15

## Purpose
This directory contains operational helper scripts for local development, release packaging, artifact verification, lockfile checks, and convenience tooling.

## Important scripts
- `bootstrap_local.sh` — local environment bootstrap helper
- `dev_prereqs_check.sh` — verifies required host tooling (`docker`, `docker compose`, `python3`, `uv`, `rustc`, `cargo`, `node`, `npm`, `corepack`)
- `get_demo_token.sh` — obtain a local demo token
- `smoke_test.sh` — run basic local smoke checks
- `check_lockfiles.py` — verify required lockfiles exist and look real
- `package_release.py` — create a clean release zip
- `verify_artifact.py` — verify release zip contents

## CI usage

These scripts are called by GitHub Actions workflows in `.github/workflows/`:

| Script | Workflow |
|--------|----------|
| `check_lockfiles.py` | `reusable-python-ci.yml` (lockfile validation) |
| `package_release.py` | `reusable-release-build.yml`, `release.yml` |
| `verify_artifact.py` | `reusable-release-build.yml`, `release.yml` |
| `generate_readme_index.py` | `reusable-python-ci.yml` (freshness check) |
| `verify_skill_registry.py` | `reusable-python-ci.yml` |
| `generate_query_catalog.py` | `reusable-python-ci.yml` (dry-run) |

## Required preflight
- Run `make doctor` before local run/test commands.
- `make doctor` is expected to fail fast if any required dependency is missing.

## Rule
Treat scripts in this directory as part of the framework's operational contract. If a script changes, update its README references, tests, or CI usage if applicable.

## Related docs
- `docs/development/lockfiles.md`
- `docs/architecture/phase0_hardening.md`
- `RELEASE_NOTES.md`
- `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`
