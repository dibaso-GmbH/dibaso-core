# customer-master-data-pack

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-20

## Purpose

A curated built-in bundle that composes the public master-data extensions shipped with the framework:

- `customer-notes`
- `customer-linkedin-profile`
- `party-bank-accounts`

This bundle demonstrates that multiple extensions can concur without overwriting each other and can be activated through the Core Composition Framework.

## Intended usage

- reference bundle for public framework demos
- baseline bundle for downstream proprietary ERP repos
- source for future AI agents to understand bundle composition

## Activation notes

- `party-bank-accounts` is classified as `FINANCIAL_SENSITIVE`
- the resulting bundle therefore defaults to **HITL-required activation**


## Documentation note
This bundle is the best public example of how multiple extensions are composed into a curated pack through the Core Composition Framework. Review the deployment plan and sub-extension READMEs together.

## Contents

| Directory | Description |
|-----------|-------------|
| `deployment/` | Bundle manifest and deployment artifacts |
| `evidence/` | Example evidence bundle and chat transcript for the flagship workflow |
| `seed/` | Deterministic seed data for integration tests and demos |

## Related docs

- [libs/dibaso_composition/README.md](../../libs/dibaso_composition/README.md)
- [docs/architecture/core_composition_framework.md](../../docs/architecture/core_composition_framework.md)
- [docs/examples/customer_master_data_stewardship.md](../../docs/examples/customer_master_data_stewardship.md)
- [ROADMAP.md](../../ROADMAP.md)
- [seed/README.md](seed/README.md)
