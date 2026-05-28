# dibaso_ai_runtime

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`dibaso_ai_runtime` is the shared AI-provider runtime layer for the public framework.

It provides:
- provider abstraction
- deadline / retry / circuit / concurrency primitives
- OpenAI-compatible client integration
- telemetry hooks into shared observability
- offline testing support through mock-compatible APIs

## Responsibilities
- normalize AI-provider calls behind a stable interface
- keep provider-specific behavior out of calling services
- expose resilience policies that can be tested independently
- integrate with `dibaso_common.observability`

## What this package does not do
- it does not decide product-level business truth
- it does not replace the deterministic backend core
- it does not make policy decisions on behalf of services; it provides reusable runtime primitives

## Related docs
- `docs/architecture/observability_ai_runtime.md`
- `libs/dibaso_ai_runtime/AGENT_CHECKLIST.md`
- `apps/agent_api/README.md`

## Testing
Changes to this package must be backed by:
- unit tests for policy behavior
- integration tests against the OpenAI-compatible mock path

## Milestone status
Phase 1 is **signed off**. `dibaso_ai_runtime` provides deadline/retry/circuit/fallback/streaming behavior. See `ROADMAP.md` for current phase status.
