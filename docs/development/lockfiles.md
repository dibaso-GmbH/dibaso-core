# Lockfiles

This repository uses two canonical lockfiles:

- `uv.lock` for the Python workspace
- `pnpm-lock.yaml` for the frontend workspace

## Production rule

Both lockfiles must be **real resolved lockfiles**, not placeholders.

Regenerate them in a connected environment:

```bash
uv lock
corepack enable
corepack pnpm install
```

Then validate with:

```bash
python scripts/check_lockfiles.py
uv sync --frozen --all-packages --no-install-package dibaso-rust-bindings
corepack pnpm install --frozen-lockfile
```

## Docker rule

Python Dockerfiles must use:

```bash
uv sync --frozen --package <package-name>
```

The SvelteKit Dockerfile must use:

```bash
pnpm install --frozen-lockfile
```

## CI rule

CI must fail if lockfiles are missing, malformed, or placeholders.

## Current status

As of v0.1.0, both lockfiles are real resolved lockfiles — not placeholders.
Validate with `python scripts/check_lockfiles.py`.
