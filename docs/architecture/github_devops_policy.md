# GitHub DevOps Policy — dibaso-core

This document captures the CI/CD and repository governance policies for
the dibaso-core repository. It is the authoritative reference for
decisions that shape our GitHub Actions setup.

---

## Branch Protection

- The **default branch** (`main`) is protected by a GitHub ruleset.
- Direct pushes to `main` are blocked; all changes go through pull requests.
- At least **1 approval** is required, with **code-owner review** enforced.
- Stale approvals are dismissed on new commits.
- Force pushes and branch deletion are blocked.

## Release Tags

- Tags matching `v*` are protected by a tag ruleset.
- Release tags cannot be force-pushed or deleted.
- Only the release workflow (or authorized admins) should create version tags.

## Required Status Checks

Required checks are mapped to deterministic job names from reusable workflows.
See [HOWTO § Required Checks](../development/GITHUB_ACTIONS_DEVOPS_HOWTO.md#2-required-checks)
for the exact mapping.

**Invariant**: Required-check names must never change without a coordinated
ruleset update. Renaming a workflow or job key breaks the merge gate.

## Workflow Security

- **Permissions**: All workflows declare explicit minimal `permissions:`.
  No workflow relies on the default (broad) `GITHUB_TOKEN` scope.
- **Action pinning**: All third-party and first-party actions are pinned to
  immutable full-length commit SHAs. Human-readable version comments are
  required next to each SHA.
- **Dependabot**: Updates pinned action SHAs via grouped PRs.

## Merge Queue

- Workflow files include `merge_group` triggers so the merge queue can be
  enabled at any time without code changes.
- **Current status**: Not activated. Enable when team concurrency warrants it
  (recommended threshold: ≥5 active contributors).

## Concurrency

- CI runs use concurrency groups keyed on `github.ref`. Superseded runs on
  the same branch/PR are cancelled automatically.
- Release workflows use `cancel-in-progress: false` — a release in progress
  is never cancelled.

## Dependency Management

- **Dependabot** monitors: `github-actions`, `pip`, `npm`, `cargo`, `docker`.
- GitHub Actions updates are grouped into single PRs.
- **Dependency Review** fails PRs that introduce dependencies with
  high-severity known vulnerabilities.

## Code Scanning

- **CodeQL** covers Python and JavaScript/TypeScript.
- Rust is not covered by CodeQL. Alternative: `cargo audit` (manual or
  separate workflow).
- Scans run on push to `main`, PRs, and weekly (scheduled).

## Release Process

1. A maintainer creates a semantic version tag (`vX.Y.Z`).
2. The `release.yml` workflow builds the release zip and verifies it.
3. Artifact attestations are generated for provenance.
4. A GitHub Release is created with auto-generated release notes.
5. Container images and PyPI publishing are deferred until configured.

## Artifact Provenance

- Release artifacts are attested using `actions/attest-build-provenance`.
- Verification: `gh attestation verify <artifact> --repo dibaso-GmbH/dibaso-core`.

## Code Ownership

- `.github/CODEOWNERS` maps directories to responsible teams.
- Rulesets enforce code-owner review for owned paths.
- CODEOWNERS must be updated when new top-level directories are added.

## Non-Goals

- This policy does not mandate self-hosted runners.
- This policy does not mandate semantic-release or Changesets tooling.
- This policy does not mandate full GitHub Advanced Security features
  beyond what the current license plan supports.
