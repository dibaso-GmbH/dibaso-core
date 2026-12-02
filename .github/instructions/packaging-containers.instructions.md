---
applyTo: "**/pyproject.toml,uv.lock,apps/**/Dockerfile,compose/**,scripts/dev_fast_up.sh,scripts/ensure_dev_fast.sh,docker-bake.hcl"
---
# Packaging, container images & the local stack

- Declare every new import (third-party or workspace sibling) in the **importing** package's `pyproject.toml` (+ `[tool.uv.sources]` for workspace packages), then `uv lock`. `tests/lint/test_workspace_dependency_closure.py` checks each service's `uv.lock` closure against its imports.
- Images install only their service closure (`uv sync --frozen --package <service>`); the host `.venv` has the whole workspace, so host tests can pass while a container crashes on an undeclared import.
- Every Python service Dockerfile must `COPY crates` and `Cargo.toml`: `dibaso-common` hard-depends on the PyO3 `dibaso-rust-bindings`.
- Never guard security-relevant validation with an optional import plus silent fallback (e.g. `jsonschema`); declare the dependency.
- Without `uv` on the host, relock with a built image: `docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e UV_CACHE_DIR=/tmp/uvcache -v "$PWD":/work -w /work --entrypoint uv dibaso/core-api:local lock`
- "pull access denied for dibaso/…" means compose tried to pull a local-only image: bring the stack up with `--build` (the scripts do).
- A compose overlay that clears a list (e.g. `profiles`) needs `!reset []`; a plain `[]` merges with the base file.
- Building images and starting the stack is execution and follows `AGENT_TEST_MODE`. Commands: `docs/agents/COMMANDS.md`.
