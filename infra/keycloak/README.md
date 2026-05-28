# infra/keycloak

**Audience:** operators, developers, and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Reference Keycloak realm/bootstrap assets for local and on-prem development. This directory provides the identity provider configuration used by the compose stack.

## Key files

| Path | Purpose |
|------|--------|
| `realm-export/` | Pre-configured Keycloak realm export used to bootstrap authentication for local development. Contains client definitions, roles, and default users. |

## Realm export purpose

The realm export seeds Keycloak with:
- A framework realm and default clients for `core-api`, `agent-api`, `mcp-server`, and `ui-shell`
- Default development roles and users
- Token/session settings tuned for local development

## Local dev assumptions

- Keycloak runs on the default compose port and is accessible to all backend services.
- The realm export uses **development-only credentials**. These are not production-safe.
- Token validation in backend services assumes the Keycloak issuer URL matches the compose service name.

## Security warnings

- **Never commit real secrets, production keys, or customer-specific realm exports to this directory.**
- The exported realm contains development-only passwords. Rotate all credentials for any deployment beyond local development.
- If you modify the realm export, update the relevant compose docs and backend service configuration.

## Related docs

- [README.md](../../README.md)
- [apps/ui_shell/README.md](../../apps/ui_shell/README.md)
- [apps/core_api/README.md](../../apps/core_api/README.md)
- [compose/README.md](../../compose/README.md)
- [SECURITY.md](../../SECURITY.md)
