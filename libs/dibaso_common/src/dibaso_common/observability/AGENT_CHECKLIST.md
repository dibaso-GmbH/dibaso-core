# dibaso_common.observability — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to the observability subpackage — the shared observability substrate (logging, metrics, tracing helpers) used by all backend services.

## Read before changing anything
- `libs/dibaso_common/src/dibaso_common/observability/README.md`
- `docs/architecture/observability_ai_runtime.md`

## Required outputs for non-trivial changes
- add tests for every new metric, middleware behavior, or redaction rule
- keep logs and metrics low-cardinality and correlation-safe
- document any config-surface changes

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- log raw prompts, JWTs, bearer tokens, or raw document content by default
- confuse request_id and trace_id
- introduce high-cardinality labels into metrics

## Related docs

- `libs/dibaso_common/src/dibaso_common/observability/README.md`
- `docs/architecture/observability_ai_runtime.md`
