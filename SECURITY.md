# Security Policy

## Reporting a vulnerability

Please do **not** open public GitHub issues for security vulnerabilities.

Instead, report privately using one of these channels:

- Email: security@dibaso.example (placeholder — replace in your org)
- Or: GitHub Security Advisories (recommended)

Include:

- affected component(s)
- steps to reproduce
- potential impact
- any proof-of-concept (PoC) details

## Scope

Security-relevant areas include (not limited to):

- authentication / authorization
- SecurityContext claim parsing
- Postgres RLS patterns
- Wasm skill validation / sandboxing
- audit log integrity
- supply-chain safeguards

## Automated security scanning

- **CodeQL** scans Python and JavaScript/TypeScript on every push to `main`, every PR, and weekly. See `.github/workflows/codeql.yml`.
- **Dependency Review** blocks PRs that introduce high-severity vulnerable dependencies. See `.github/workflows/dependency-review.yml`.
- **Dependabot** alerts on known vulnerabilities in the dependency graph (Python `uv.lock` and `requirements.txt`, npm, Cargo, GitHub Actions) and opens update PRs for the `uv`, `npm`, `cargo`, `docker` and `github-actions` ecosystems. See `.github/dependabot.yml`.

## Supported versions

This project is under active development. Security fixes are applied to the main branch.
