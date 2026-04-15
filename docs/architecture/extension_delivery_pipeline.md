
# Extension Delivery Pipeline (Preview → Standard Tests → Zero-Downtime Promotion)

dibaso-core treats every prompt-driven redesign as an **extension delivery pipeline**, not a direct production mutation.

## Pipeline stages

1. **Intent extraction**
   - convert natural language into a deterministic change request

2. **Metadata synthesis**
   - generate field patches, security rules, UI placement, MCP tool diffs, and generated test plans

3. **Concurrence planning**
   - scan all active extensions for hard conflicts
   - establish execution order using:
     - dependencies
     - before/after edges
     - user overrides
     - stable tie-breakers

4. **Preview environment creation**
   - clone an isolated PostgreSQL template database
   - apply migrations and metadata patches
   - refresh API/UI/tool schema caches

5. **Validation**
   - run the **standard framework regression suite**
   - run extension-specific generated tests
   - block promotion if any hard conflicts or test failures occur

6. **Promotion policy**
   - additive-only extensions with no hard conflicts may auto-promote
   - non-additive or conflicting changes require HITL approval

7. **Production rollout**
   - apply additive migration online
   - refresh metadata/API/UI/tool caches
   - activate extension
   - expected downtime: **virtually zero**

## Why this is safe

- Additive changes are isolated in companion tables / additive columns.
- Preview uses hermetic environments, so tests do not collide with shared mutable data.
- Production rollout never rewrites the base app in place.
- Extensions concur instead of overwriting each other.
