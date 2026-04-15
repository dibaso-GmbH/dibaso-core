# Extension-on-Extension Performance Analysis

## The risk

As more extensions are layered onto the same logical entity, several performance risks appear:

1. **Wide projections** — default list/card views may grow until they fetch too many fields.
2. **Join amplification** — if every extension adds new joins or subqueries to default endpoints, hot paths degrade.
3. **Metadata merge cost** — many patches targeting the same view increase patch planning/merge overhead.
4. **Index drift** — newly-added fields become searchable/filterable without deliberate index design.
5. **Slow admin UX** — rendering every secondary/tertiary tab on initial card load hurts perceived performance.

## Honest assessment for the bank-account extension

This extension is the **largest public example so far**. It is still suitable for near-zero-downtime rollout because it is additive, but it is **not** a low-risk, auto-promote extension.

Reasons:
- it adds multiple tables and indexes
- it introduces sensitive financial data
- it introduces optional external validation behavior
- it expands the customer and vendor card UIs with a new nested submodel

## Mitigations required by the framework

### 1. Compile the effective model
Do not re-merge dozens of patches at request time. The framework should compile an **effective metadata snapshot** per entity/view after extension activation.

### 2. Keep the hot path narrow
The new Bank Accounts tab must be **lazy loaded**. Default customer/vendor list views must not include bank-account data.

### 3. Limit default joins
Customer and vendor card payloads should return only summary counts for bank accounts unless the tab is opened.

### 4. Use role-specific projections
Finance roles may receive full bank-account sections; general internal roles may receive masked summaries; partner portals receive none.

### 5. Index only deliberate lookup paths
Examples:
- `tenant_id + iban_hash`
- `tenant_id + party_id + role_scope + usage_type`
- partial unique index for default bank account flags

### 6. Treat external validation as asynchronous enrichment
Online save must rely on deterministic local validation only. External IBAN verification should be best-effort and non-blocking.

## Recommendation

Extension-on-extension does **not** become a significant runtime performance issue **if**:
- metadata is compiled to an effective view
- default projections stay lean
- heavy relational tabs are lazy loaded
- additive indexes are designed consciously
- extension bundles are reviewed for projection sprawl
