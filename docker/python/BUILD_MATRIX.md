# Python build matrix (Phase 0)

dibaso-framework supports **two Python 3.14 build variants**.

## 1. Standard CPython 3.14 (default)
Use for:
- `core-api`
- `agent-api`
- `mcp-server`
- `knowledge-service`
- `ui-shell` backend routes

Why:
- maximum package compatibility
- async I/O dominates most request paths
- simplest operational baseline

Base image:
- `python:3.14-slim`

## 2. Free-threaded CPython 3.14t (opt-in)
Use for:
- CPU-heavy worker jobs
- aggregation or simulation services
- experimentation with thread-parallel Python workloads

Why:
- true multi-core scaling for suitable pure-Python / compatible extension workloads

Base image:
- built from `docker/python/Dockerfile.free-threaded`

## Recommendation
Start with **standard CPython 3.14** everywhere.
Move individual services to free-threaded builds only after validating:
- dependency compatibility
- performance benefit
- operational stability

## Build selection
Standard:
```bash
docker buildx bake core-api-runtime
```

Free-threaded:
```bash
docker buildx bake python-free-threaded
docker buildx bake core-api-runtime-ft
```

## Important note
The repository contains **real resolved lockfiles** (`uv.lock`, `pnpm-lock.yaml`)
generated in a connected Python 3.14 / Node.js environment. These are not
placeholders. CI enforces frozen installs against them.

Before cutting a production release:
1. verify lockfiles are current with `python scripts/check_lockfiles.py`
2. verify builds on Python 3.14
3. verify the free-threaded variant only for services that need it


## CI smoke test requirement

The free-threaded image path (`core-api-runtime-ft`) is built by `.github/workflows/free-threaded.yml`, started by hand
until psycopg ships a cp314t build; it then returns to every PR run.
This is currently a smoke-build target, not a full runtime qualification.
