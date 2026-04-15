# Phase 0 sign-off blockers

> **Historical record only.** Phase 0 has been signed off as of `v0.1.0`. This file is no longer current source of truth.
> For the current roadmap and phase status, see [ROADMAP.md](../../ROADMAP.md) and [RELEASE_NOTES.md](../../RELEASE_NOTES.md).

~~Phase 0 cannot be signed off until the following blocker is resolved:~~

The following blocker was resolved prior to Phase 0 sign-off:

1. **Real lockfiles must be generated in a connected environment**
   - `uv.lock` must be regenerated with `uv lock` using Python 3.14
   - `pnpm-lock.yaml` must be regenerated with `corepack pnpm install`

After regenerating the lockfiles, re-run:

```bash
python scripts/check_lockfiles.py
uv sync --frozen --all-packages --no-install-package dibaso-rust-bindings
corepack pnpm install --frozen-lockfile
docker compose -f compose/docker-compose.yml config --quiet
docker compose -f compose/docker-compose.yml --profile full config --quiet
python scripts/package_release.py --src . --output dist/dibaso-framework.zip --manifest artifact-manifest.json
python scripts/verify_artifact.py dist/dibaso-framework.zip
```

~~Until that is done, this repository is **hardened**, but **Phase 0 is not formally signed off**.~~

**Phase 0 was signed off in `v0.1.0` on 2026-03-19.**
