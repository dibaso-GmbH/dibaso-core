# Query Generation Policy

## Query classes

| Class | Description | Auto-generation | Approval |
|-------|-------------|-----------------|----------|
| `lookup` | Single-row PK lookup | Yes (standard tables) | AUTO_RULE |
| `detail` | All queryable columns for a PK | Yes (standard tables) | AUTO_RULE |
| `list` | Paginated column listing | Yes (standard tables) | AUTO_RULE |
| `aggregate` | COUNT, SUM, etc. | No (explicit spec) | DETERMINISTIC_CHECK |
| `relationship_expansion` | Multi-table join following declared paths | No (explicit spec) | DETERMINISTIC_CHECK or HUMAN_HITL |
| `projection_read` | Materialised view read | No (explicit spec) | DETERMINISTIC_CHECK |
| `gateway_read` | External service gateway | No (explicit spec) | HUMAN_HITL |

## Table mutability classes

| Class | Examples | Auto-gen | Writes in catalog |
|-------|----------|----------|-------------------|
| `core_canonical` | mdm.party, mdm.person | lookup/detail/list | Never |
| `append_only_ledger` | audit.event_log | list only | Never |
| `extension_projection` | mdm.customer_profile_ext | None (extension spec) | Never |
| `gateway_projection` | (future) | None | Never |

## Join safety rules

1. Every JOIN must reference a declared `relationship_id` in `platform.relationship_catalog`.
2. Total `depth_cost` across all joins ≤ `max_join_depth` (default: 3).
3. Cartesian products (no matching relationship) are rejected at compile time.
4. `relationship_expansion` queries must declare intended depth.

## Classification gates

- Queries producing `FINANCIAL_SENSITIVE` results require matching `required_capabilities`.
- First-time queries touching financial data require `HUMAN_HITL` approval.
- `CONFIDENTIAL` data is permitted with `DETERMINISTIC_CHECK` if joins are safe.

## Approval modes

### AUTO_RULE
Auto-approve if ALL conditions hold:
- Single-table read (no joins)
- `query_class` ∈ {`lookup`, `detail`, `list`}
- No `FINANCIAL_SENSITIVE` classification
- Diff from prior version is additive columns only

### DETERMINISTIC_CHECK
Auto-approve if ALL conditions hold:
- Joins follow declared relationship paths
- `depth_cost` ≤ `max_join_depth`
- Classification metadata is complete
- No structural SQL changes beyond column additions

### HUMAN_HITL
Required for:
- Structural changes (new joins, removed columns)
- First-time `FINANCIAL_SENSITIVE` access
- `relationship_expansion` above depth 2
