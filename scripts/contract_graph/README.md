# Contract graph

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-09

## Purpose

Deterministic check of cross-boundary contracts (plan `_devel/archive/181_contract_graph_ci_gates.yaml`). It extracts facts from the code (FastAPI routes, UI calls and links, SvelteKit pages) without network, Docker or Node, and compares them with the human-owned manifest `contracts/topology.yaml`. Known violations sit in `contracts/baseline.json`, which may only shrink.

## Commands

```bash
.venv/bin/python -m scripts.contract_graph check          # exit 1 on a new violation or a stale baseline entry
.venv/bin/python -m scripts.contract_graph extract        # graph as sorted JSON (nodes, edges)
.venv/bin/python -m scripts.contract_graph query /v1/hitl # nodes whose id contains the text, with their edges
```

## Rules

| ID | Check |
|---|---|
| `CG-ROUTE-001` | Every UI/package HTTP call (method + path, query dropped) reaches a route of the service its proxy prefix (`ui.proxies`) or client (`ui.clients.<fn>.service`) targets; other paths must be SvelteKit endpoints of `ui.service`. |
| `CG-ROUTE-002` | Every internal link (`href`, `goto`) reaches a SvelteKit page; `(group)` directories are dropped, `[param]` is a parameter. |
| `CG-ROUTE-003` | A call or link whose URL is not a literal needs a `contract: base=<prefix>` annotation (replaces a non-literal leading `${...}`; same or previous line) or a baseline entry. |

## Model

Nodes: `service`, `route` (FastAPI and SvelteKit endpoints), `ui_call`, `ui_link`, `ui_page`. Edges: `service -SERVES-> route`, `ui_call -TARGETS-> route`, `ui_link -TARGETS-> ui_page`. Template-literal and Svelte `{...}` parts become `{}`.

FastAPI routes come from the `app` named per service in `topology.yaml`: route decorators plus `include_router` chains through imports, relative imports, local `APIRouter`s and the declared `router_factories`. An `include_router` target the extractor cannot resolve fails the run instead of being skipped.

## Baseline

`check --update-baseline` rewrites `contracts/baseline.json` from the current violations. Use it only to remove fixed entries or, with code-owner review, to accept a violation on purpose. Entries are keyed on rule, file and detail without the line number, so edits elsewhere in a file do not invalidate them; a second identical violation in the same file is covered by the same entry.

## Known limits

- TS/Svelte extraction is regex-based; calls go through the clients listed in `ui.clients`, wrappers listed in `ui.exempt` are not call sites.
- Rest parameters (`[...path]`) are treated as one segment; proxies are resolved by prefix before SvelteKit endpoints are consulted, and the methods a proxy endpoint exports are not checked.
- `include_router(..., prefix=...)`, `api_route` and websocket routes are not extracted.

## Related docs

- `contracts/topology.yaml`, `contracts/baseline.json`
- `docs/agents/COMMANDS.md`
