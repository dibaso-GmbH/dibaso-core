# dibaso_testkit

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-08

## Purpose
`dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests. Services never depend on it.

## Contents
- `PostgresTestEnvFactory`: one `postgres:17-alpine` container per test session; `isolated_db()` creates a fresh database from `infra/postgres/initdb` (demo seeds `90_*` excluded) and drops it afterwards. `tests/conftest.py` wraps it as `pg_factory` / `pg_env`.
- `PostgresTestEnv.dsn` connects as the owner `dibaso` (superuser, RLS bypassed); `PostgresTestEnv.app_dsn` connects as the non-superuser `dibaso_app`, so RLS applies. Tenant-isolation tests use `app_dsn`.
- `create_vllm_openai_mock_app(mode=...)`: offline OpenAI-compatible mock (chat, streaming, tool calls, embeddings, failure modes) for AI-runtime tests.
- `suite_runner`: parse a `dibaso-suite-manifest/v1` and run each case as a subprocess (`docs/testing/standard_suite_runner.md`).

## Related docs
- `tests/README.md`
- `docs/testing/README.md`
- `libs/dibaso_testkit/AGENT_CHECKLIST.md`

## Milestone status
Phase 1 is **signed off**. `dibaso_testkit` supports offline and isolated validation of the flagship workflow and runtime contracts. See `ROADMAP.md` for current phase status.
