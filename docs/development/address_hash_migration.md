# Address Hash Migration Strategy

## Problem

Normalization improvements (GeoNames resolver now, libpostal in the future) can change the output of `canonical_city()` and `canonical_street()`, which changes `address_hash`. Existing rows in `mdm.location` use the old hash. Without a documented strategy, contributors may silently break location dedup.

## Strategy: Dual-Lookup with Version

### Overview

Each row in `mdm.location` carries a `norm_version` column (integer, default 1). When normalization logic changes materially, the version is bumped. The dedup flow checks the current version first, then falls back to previous versions.

### Schema

```sql
ALTER TABLE mdm.location ADD COLUMN norm_version INTEGER DEFAULT 1;
```

### Lookup Flow

1. `create_or_merge_contact()` computes the address hash using the **current** normalization version.
2. It queries `mdm.location` with `WHERE address_hash = $hash AND norm_version = $current_version`.
3. If no match, it falls back: `WHERE address_hash = $hash` (any version).
4. If still no match, a new location is created with `norm_version = $current_version`.

### What Constitutes a "Material Change"

A material change is any modification to the normalization pipeline that causes the same raw input to produce a different `address_hash`. Specifically:

- **New libpostal expansion rules** — e.g. "str." → "strasse" where it previously passed through.
- **GeoNames canonical name change** — e.g. a country already loaded gets updated place names that change the resolved canonical form for existing aliases.
- **Street normalization alias changes** — additions or removals in `aliases.toml` that affect the canonical street output for existing data.
- **Hash algorithm change** — switching from SHA-256 or changing the payload format.

Changes that do **not** require a version bump:

- Adding a new country to GeoNames (no existing data affected).
- Bug fixes that don't change output for valid inputs.
- Adding new fields to `ContactNormalization` that don't affect `address_hash`.

### Backfill Script

When a version bump occurs, contributors should provide a backfill script (following the pattern of `scripts/backfill_phonetic_columns.py`) that:

1. Reads all rows with `norm_version < $new_version`.
2. Re-normalizes the raw address fields using the new pipeline.
3. Updates `address_hash` and sets `norm_version = $new_version`.
4. Processes in batches with commit per batch.
5. Is idempotent — skips rows already at the target version.

### Version History

| Version | Date | Change | Notes |
|---------|------|--------|-------|
| 1 | 2026-02-26 | Initial | Python fallback normalizer + GeoNames resolver |

### References

- `libs/dibaso_examples/src/dibaso_examples/rust_hooks.py` — normalization implementation
- `libs/dibaso_examples/src/dibaso_examples/master_data.py` — `create_or_merge_contact()` flow
- `scripts/backfill_phonetic_columns.py` — backfill pattern reference
