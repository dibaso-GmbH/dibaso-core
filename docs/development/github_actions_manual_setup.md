# GitHub Actions / CI/CD / DevOps HOWTO for dibaso-core

> **Status: Implemented** (2026-04-15).  All in-repo deliverables are in
> place.  Only manual GitHub settings (rulesets, environments, Dependabot
> activation, CodeQL) remain — see the _Manual setup_ sections below.

This guide explains the **manual repository and organization setup** required to make dibaso-core state of the art for CI/CD, branch protection, releases, and supply-chain security.

It complements:
- Implementation plan: `_devel/archive/005_2_github_actions_devops_state_of_the_art.yaml` (status: implemented)
- Live HOWTO: `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`
- Policy doc: `docs/architecture/github_devops_policy.md`

---

## 1. What “done” looks like

When this HOWTO is fully implemented, dibaso-core should have:

- a protected default branch enforced by **GitHub rulesets**
- **required status checks** for CI
- **CODEOWNERS** and required code-owner reviews
- optional **merge queue** with `merge_group`-aware workflows
- GitHub Actions workflows using **least-privilege permissions**
- workflows pinned to **immutable SHAs**
- reusable workflows for Python, frontend, release, and security logic
- automated releases from **semantic version tags**
- **artifact attestations** for release outputs
- **Trusted Publishing** to PyPI via OIDC
- **Dependabot** + **Dependency Review**
- **CodeQL / code scanning**
- environment-gated publish/release steps with required reviewers

---

## 2. Review of the current workflow

The current `ci` workflow is already solid for a framework repo:

### It already does well
- Python 3.14 setup
- uv-based frozen installs
- lockfile validation
- Ruff + tests
- docs freshness checks
- contract tests
- skill registry verification
- query-catalog dry run
- integration tests with Docker / Testcontainers
- frontend checks
- release artifact verification
- compose validation
- a free-threaded smoke build

### Gaps addressed ✅

All of the following gaps have been resolved:

- ~~no explicit `permissions:` blocks~~ → all 8 workflows have explicit `permissions:`
- ~~actions are referenced by mutable major tags~~ → all pinned to immutable SHAs
- ~~no `merge_group` trigger~~ → `ci.yml` triggers on `merge_group`
- ~~no `concurrency` controls~~ → `ci.yml` and `release.yml` have concurrency groups
- ~~no `timeout-minutes`~~ → every job has `timeout-minutes`
- ~~no reusable workflows~~ → 3 reusable workflows (python, frontend, release-build)
- ~~no CODEOWNERS in-repo~~ → `.github/CODEOWNERS` (42 lines)
- ~~no Dependabot config~~ → `.github/dependabot.yml` with grouped actions updates
- ~~no Dependency Review workflow~~ → `.github/workflows/dependency-review.yml`
- ~~no CodeQL workflow~~ → `.github/workflows/codeql.yml` (Python + JS/TS)
- ~~no tag-triggered release/publish workflow~~ → `.github/workflows/release.yml`
- ~~no artifact attestations~~ → `attest-build-provenance` in release workflow
- ~~no documented GitHub rulesets / environment configuration~~ → HOWTO + policy doc

---

## 3. CODEOWNERS ✅

Implemented at `.github/CODEOWNERS`.

Actual ownership map uses two teams:
- `@dibaso-GmbH/core-team` — all application, library, frontend, script, doc, and CI code
- `@dibaso-GmbH/infra-team` — `/infra/`, `/compose/`, `/docker/`

> **Prerequisite**: Create these teams in the `dibaso-GmbH` GitHub organization
> before CODEOWNERS enforcement takes effect.

---

## 4. Configure GitHub Rulesets (preferred over legacy branch protection)

Use **Rulesets** for the default branch and release tags.

### Default branch ruleset
Target:
- the default branch (for example `main`)

Recommended rules:
- require pull request before merge
- require required status checks to pass
- require review from code owners
- require at least 1–2 approving reviews
- optionally dismiss stale reviews on new commits
- require merge queue (if you want serialized merges)
- block force pushes
- block branch deletion
- optionally require linear history

### Important
If you enable **merge queue**, your required workflows **must** also trigger on `merge_group`, otherwise queued merges will fail because required checks will not report.

### Tag ruleset
Create a ruleset targeting release tags such as:
- `v*`

Recommended rules:
- prevent deletion of release tags
- restrict who/what can create or update release tags
- ideally only allow release automation and designated maintainers

---

## 5. Required status checks ✅

The following stable check names should be configured as required in the
default-branch ruleset:

| Required Check Name | Workflow / Job |
|---------------------|----------------|
| `ci-python / lint-and-tests` | `reusable-python-ci.yml` → `lint-and-tests` |
| `ci-python / integration-docker` | `reusable-python-ci.yml` → `integration-docker` |
| `ci-frontend / frontend` | `reusable-frontend-ci.yml` → `frontend` |
| `ci-release-build / release-verify` | `reusable-release-build.yml` → `release-verify` |
| `rust-bindings` | `ci.yml` → `rust-bindings` |
| `devel-taxonomy` | `ci.yml` → `devel-taxonomy` |
| `lint-imports` | `ci.yml` → `lint-imports` (import-linter step continue-on-error) |
| `scan` | `security.yml` → `scan` |

**Not required:** `free-threaded-smoke` in `free-threaded.yml`, run by hand until the cp314t image builds.

### Important
Required check names should be **stable**.  
If you refactor workflows/jobs, update the ruleset accordingly.

### GitHub quirk
Required status checks must have completed successfully in the repository recently in order to be selectable in branch protection/rulesets.

---

## 6. Merge queue support ✅

The `ci.yml` workflow already includes `merge_group` in its triggers.
Merge queue can be enabled in GitHub Settings at any time without code changes.

If you enable merge queue:

1. update required workflows to trigger on:
   - `pull_request`
   - `merge_group`

2. ensure required checks still report under the expected names

3. document this in the workflow comments and in the policy docs

Without `merge_group`, merge queue will not work properly with GitHub Actions required checks.

---

## 7. Environments (manual setup required)

Create GitHub **Environments** for gated release/publish steps.

Recommended environments:
- `release`
- `pypi`
- `ghcr-prod`
- optionally `docs-prod`

For each environment, configure:
- required reviewers
- allowed branches/tags
- environment secrets only if truly needed

### Recommended pattern
- build/test jobs run without environment gates
- publish/release jobs require environment approval

---

## 8. PyPI Trusted Publishing

If you publish Python packages publicly, use **PyPI Trusted Publishing**.

### Why
It avoids storing long-lived API tokens in GitHub secrets.  
GitHub Actions presents an OIDC identity token, and PyPI mints a short-lived token for that workflow.

### Manual PyPI setup
For each public package:
1. create or identify the PyPI project
2. go to PyPI project settings
3. configure a **Trusted Publisher**
4. match:
   - repository
   - workflow file path
   - environment (if required)
   - branch/tag constraints

### GitHub workflow requirements
The publishing job must include:
- `id-token: write`

### Important
Do not add a `PYPI_API_TOKEN` secret if you are using Trusted Publishing.

---

## 9. GHCR publishing

If publishing container images to GitHub Container Registry:

- use `GITHUB_TOKEN` with `packages: write`
- decide package visibility policy
- standardize image names

Recommended naming:
- `ghcr.io/dibaso-GmbH/dibaso-core-api`
- `ghcr.io/dibaso-GmbH/dibaso-agent-api`
- etc.

---

## 10. Artifact attestations ✅

Implemented in `.github/workflows/release.yml` using `actions/attest-build-provenance`.

Enabled build provenance for:
- release zips
- wheels/sdists
- container images

### Workflow requirements
Attesting jobs need:
- `id-token: write`
- `attestations: write`

### Human verification
Document how to verify provenance with:
- `gh attestation verify`

This should become part of release validation.

---

## 11. Dependabot ✅

Implemented at `.github/dependabot.yml`.

Configured ecosystems:
- `github-actions`
- `pip`
- `npm`
- `cargo`
- `docker`

GitHub Actions updates are **grouped** into single PRs to reduce reviewer fatigue
from SHA-pinned action updates.

Recommended policy:
- weekly or biweekly updates
- separate grouping where sensible
- smaller update batches for core runtime dependencies

### Note
Dependabot-triggered workflows have restrictions; keep your workflows compatible with bot PRs.

---

## 12. Dependency Review ✅

Implemented at `.github/workflows/dependency-review.yml`.
Fails PRs that introduce dependencies with high-severity vulnerabilities.

This is especially important for:
- GitHub Actions changes
- Python dependency updates
- frontend dependency changes

---

## 13. Code scanning / CodeQL ✅

Implemented at `.github/workflows/codeql.yml`.

Covers:
- ✅ Python
- ✅ JavaScript / TypeScript
- ❌ Rust (not supported by CodeQL — consider `cargo audit`)

Runs on push to `main`, PRs, and weekly (scheduled Mondays 06:00 UTC).

### Alternative: Default Setup
You can switch to GitHub’s default CodeQL setup via **Settings → Code security → Code scanning**
and remove the workflow file.

---

## 14. Action pinning policy ✅

All workflow actions are pinned to **full-length SHAs** with human-readable
version comments.

### Why
This is GitHub’s strongest immutability guidance for action references.

### Human maintenance rule
When updating an action:
1. verify the SHA belongs to the expected upstream action repository
2. record the human-readable tag/version in a comment if useful
3. let Dependabot raise PRs for SHA updates where possible

---

## 15. Least-privilege workflow permissions ✅

Every workflow/job has explicit `permissions:` blocks.

Recommended default:
```yaml
permissions:
  contents: read
```

Then add only what is needed, for example:
- `id-token: write` for OIDC/trusted publishing/attestations
- `packages: write` for GHCR
- `attestations: write` for provenance
- `pull-requests: write` only if a workflow comments on PRs

Do not rely on broad default token permissions.

---

## 16. Concurrency and timeouts ✅

All jobs have `timeout-minutes`. Both `ci.yml` and `release.yml` have concurrency groups.

Implemented concurrency patterns:
```yaml
# ci.yml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

# release.yml
concurrency:
  group: release-${{ github.ref }}
  cancel-in-progress: false  # Never cancel a release in progress.
```

Exception:
- do **not** cancel release publishing workflows once a publish step has begun

---

## 17. Reusable workflows ✅

Implemented:
- `.github/workflows/reusable-python-ci.yml` — lint, unit tests, contract tests, integration
- `.github/workflows/reusable-frontend-ci.yml` — typecheck, lint, test
- `.github/workflows/reusable-release-build.yml` — release zip build + compose validation

Orchestrated by `.github/workflows/ci.yml` via `workflow_call`.

---

## 18. Caching ✅

### uv
Cached via `astral-sh/setup-uv` with `enable-cache: true` and
`cache-dependency-glob: "uv.lock"`.

### pnpm
Cached via `actions/setup-node` with `cache: pnpm` and
`cache-dependency-path: pnpm-lock.yaml`.

---

## 19. Manual validation checklist

After implementing the workflows and docs, manually verify:

### In GitHub repository settings
- rulesets exist for default branch and release tags
- required checks are configured correctly
- code-owner review is required
- merge queue is enabled if intended
- environments exist and have required reviewers

### In PyPI
- trusted publisher is configured for each package

### In GHCR
- image visibility and naming are correct

### In workflows
- actions are pinned
- permissions are minimal
- merge_group is present where needed

---

## 20. Rollout order (completed)

All in-repo steps are done. Executed order:

1. ✅ Refactored workflows into reusable pieces (GA-001)
2. ✅ Added CODEOWNERS (GA-010)
3. ✅ Added explicit permissions (GA-002)
4. ✅ Pinned all actions to SHAs (GA-003)
5. ✅ Added concurrency, timeouts, merge_group (GA-004)
6. ✅ Added dependency caching (GA-005)
7. ✅ Added Dependabot + Dependency Review + CodeQL (GA-006)
8. ✅ Added release workflow (GA-007)
9. ✅ Added artifact attestations (GA-008)
10. ✅ Documented HOWTO and policy (GA-013)
11. ✅ Updated README, TECHNICAL_README, CONTRIBUTING, SECURITY

**Remaining manual steps:**
- Configure rulesets and required checks in GitHub Settings
- Create `release` environment → uncomment `environment: release` in `release.yml`
- Enable Dependabot alerts + version updates
- Enable CodeQL / code scanning
- Create `@dibaso-GmbH/core-team` and `@dibaso-GmbH/infra-team` teams

---

## 21. Docs added/updated ✅

Added:
- ✅ `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`
- ✅ `docs/architecture/github_devops_policy.md`

Updated:
- ✅ `README.md` — CI/CD section, key docs table
- ✅ `TECHNICAL_README.md` — CI/CD links
- ✅ `CONTRIBUTING.md` — CI pipeline section
- ✅ `SECURITY.md` — Automated security scanning section
- ✅ `README_INDEX.md` — regenerated
- ✅ `AGENT_CHECKLIST_INDEX.md` — regenerated

---

## 22. Final human sign-off criteria

Do not call the repo “state of the art” in GitHub-native DevOps until all of these are true:

- default branch protected by ruleset
- required checks stable and enforced
- code-owner review required
- merge queue works with merge_group
- workflows pinned and least-privilege
- Dependabot + Dependency Review active
- CodeQL active or clearly documented
- release workflow publishes artifacts automatically
- trusted publishing works
- provenance attestations exist
- HOWTO is complete enough that another maintainer can reproduce the setup

---

> **Note**: The live, maintained versions of this guidance are:
> - `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` (manual GitHub settings)
> - `docs/architecture/github_devops_policy.md` (governance policy)
>
> This `_devel/` file is the original planning document and is kept for
> historical reference.