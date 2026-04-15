# UI end-to-end tests

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
Playwright-based end-to-end coverage for the SvelteKit UI shell.

## What belongs here
- omnibar flows
- list/card rendering
- personalization persistence
- approval/evidence drawer flows

## Rules
- tests must be deterministic
- prefer isolated data/setup over shared mutable state
- update tests when contracts, examples, migrations, or extension behavior change

## See also
- `tests/README.md`
- `libs/dibaso_testkit/README.md`
- `docs/testing/README.md`
