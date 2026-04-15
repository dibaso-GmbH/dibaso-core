# Phase 0 hardening

> **Status:** Phase 0 has been signed off as of `v0.1.0`. The criteria below were met and verified. For the current roadmap, see [ROADMAP.md](../../ROADMAP.md).

Phase 0 is complete **only** when all of the following are true:

1. `uv.lock` is a real resolved lockfile generated with `uv lock` in a connected Python 3.14 environment.
2. `pnpm-lock.yaml` is a real workspace lockfile generated with `pnpm install` in a connected environment.
3. CI uses frozen installs:
   - `uv sync --frozen --all-packages --no-install-package dibaso-rust-bindings`
   - `corepack pnpm install --frozen-lockfile`
4. All schema-owning services expose both `runtime` and `migrator` image targets.
5. `compose/docker-compose.yml` is syntactically valid and passes:
   - `docker compose -f compose/docker-compose.yml config --quiet`
   - `docker compose -f compose/docker-compose.yml --profile full config --quiet`
6. Release packaging excludes generated artifacts.
7. Release verification rejects malformed lockfiles, malformed compose files, and dirty artifacts.
8. The standard vs free-threaded Python build matrix is documented and represented in the build targets.

## Lockfile status

As of v0.1.0, both lockfiles are **real resolved lockfiles**:

- `uv.lock` — 108 packages resolved for Python 3.14 (generated with `uv lock`)
- `pnpm-lock.yaml` — 115 packages across 7 workspace projects (generated with `pnpm install`)

CI enforces frozen installs against these lockfiles. The validation script
`scripts/check_lockfiles.py` rejects placeholders and malformed files.
