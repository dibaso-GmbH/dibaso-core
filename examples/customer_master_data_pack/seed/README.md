# Seed data for customer master data stewardship

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-20

## Purpose

Deterministic seed data used by integration tests and demos of the flagship
Customer Master Data Stewardship workflow.

## Contents

| File | Description |
|------|-------------|
| `customer_master_data_seed.json` | Pre-defined contacts that exercise all four ambiguity outcomes |

## Ambiguity outcomes covered

| Seed pair | Expected outcome |
|-----------|-----------------|
| Contact A alone | `CREATED_NEW_PARTY_NEW_LOCATION` |
| Contact B (same address as A, different name) | `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION` |
| Contact C (fuzzy name match with A, different address) | `POSSIBLE_DUPLICATE_REVIEW_REQUIRED` |
| Contact A again (same name + same address) | `EXISTING_MATCH_FOUND` |

## Usage

Load the seed data before running the flagship workflow integration tests.
The JSON format is consumed directly by test fixtures and example scripts.

## Related docs

- [examples/customer_master_data_pack/README.md](../README.md)
- [docs/examples/customer_master_data_stewardship.md](../../../docs/examples/customer_master_data_stewardship.md)
