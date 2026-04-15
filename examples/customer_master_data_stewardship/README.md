# Customer Master Data Stewardship — Flagship Workflow

> **Audience:** Contributors, integrators, AI agents | **Last reviewed:** 2026-03-24

## Purpose

This is the **primary public flagship workflow** for the dibaso-core framework. It exercises the full stack end-to-end — deterministic APIs, metadata-driven UI, MCP tools, agent routing, HITL ambiguity handling, evidence, and extensions — through a single coherent customer master-data stewardship story.

## What this directory contains

| Path | Description |
|------|-------------|
| `seed/seed_data.json` | Deterministic seed dataset with ambiguous customer scenarios |
| `docs/workflow.md` | Full workflow contract with sequences and decision paths |
| `docs/evidence_bundle_example.json` | Example evidence bundle showing inputs and final decisions |
| `tests/test_workflow_api.py` | Integration tests covering happy path and HITL path |
| `tests/test_workflow_ui.md` | Manual UI test steps for browser-based verification |

## Why this is the flagship workflow

Customer master-data stewardship is the best single-workflow demonstration because it:

1. **Exercises every entry point** — browser UI, direct API, agent chat, MCP tools
2. **Covers all ambiguity paths** — clean create, address collision, duplicate detection, HITL review
3. **Requires extensions** — uses customer_notes, customer_linkedin, customer_vendor_bank_accounts
4. **Produces observable evidence** — request correlation, traces, normalization evidence, HITL evidence
5. **Is deterministic** — the seed data produces predictable outcomes, making it testable and reproducible

## Quick start

```bash
# Start the stack
./scripts/dev_fast_up.sh

# Load seed data (if using demo DB)
# Seed data is auto-loaded from infra/postgres/initdb/

# Run the flagship workflow tests
pytest examples/customer_master_data_stewardship/tests/test_workflow_api.py -v
```

## Entry points

| Actor | Entry Point | Service |
|-------|-------------|---------|
| Human (browser) | UI shell omnibar → customer list | `ui_shell` |
| Human (API) | `POST /v1/examples/master-data/contacts` | `core_api` |
| AI agent (chat) | `POST /v1/examples/master-data/chat` | `agent_api` |
| MCP client | `customer_search`, `customer_commit_create`, etc. | `mcp_server` |

## Ambiguity scenarios in seed data

| Scenario | Contacts | Expected Outcome |
|----------|----------|-----------------|
| Clean create | contact_a (Rainer Meyer, Genf) | `CREATED_NEW_PARTY_NEW_LOCATION` |
| Address collision | contact_b (Acme Corp, same normalized address) | `CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION` |
| Fuzzy name duplicate | contact_c (Reiner Meier, different address) | `POSSIBLE_DUPLICATE_REVIEW_REQUIRED` → HITL |
| Exact match | contact_d (same name+address as contact_a) | `EXISTING_MATCH_FOUND` |

## Related docs

- [Workflow Contract](../../docs/examples/customer_master_data_stewardship.md)
- [Extension Bundle](../customer_master_data_pack/README.md)
- [Seed Data](../customer_master_data_pack/seed/README.md)
- [Evidence Bundle Example](../customer_master_data_pack/evidence/example_evidence_bundle.json)
- [Activation Runtime](../../docs/architecture/extension_activation_runtime.md)
