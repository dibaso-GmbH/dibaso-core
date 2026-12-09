# GitHub Actions DevOps — HOWTO

This document covers **manual configuration** required on GitHub that
cannot be stored as files in the repository. It is the human companion
to the workflow files in `.github/workflows/`.

---

## 1. Repository Rulesets

Create the following rulesets in **Settings → Rules → Rulesets**:

### Default Branch Ruleset (`main`)

| Setting | Value |
|---------|-------|
| Target branches | `main` |
| Require pull request | ✅ (1 approval minimum) |
| Require code-owner review | ✅ |
| Dismiss stale reviews | ✅ |
| Require status checks | See [Required Checks](#2-required-checks) |
| Require merge queue | Optional — enable when team size > 5 |
| Require linear history | Recommended |
| Block force pushes | ✅ |
| Block deletions | ✅ |

### Release Tag Ruleset (`v*`)

| Setting | Value |
|---------|-------|
| Target tags | `v*` |
| Block force pushes | ✅ |
| Block deletions | ✅ |

---

## 2. Required Checks

Map these required status check names to the CI workflows:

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

> **Not required:** `free-threaded-smoke` in `free-threaded.yml`, run by hand until the cp314t image builds.

> **Important**: If you rename workflow files or job keys, update rulesets
> to match. The stop condition is: never change required-check names
> without also updating the ruleset.

---

## 3. Merge Queue

If enabled, ensure:

1. All required-check workflows include `merge_group` in their `on:` trigger
   (already done in the current workflow files).
2. The merge queue batch size matches your team's PR throughput.
3. The merge method (squash/merge/rebase) is set per your preference.

> **Guidance**: Merge queue adds value when ≥5 contributors are active.
> The workflow files already include `merge_group` triggers, so enabling
> the queue requires only a settings toggle — no code changes.

---

## 4. Environments

Create these environments in **Settings → Environments**:

### `release`

| Setting | Value |
|---------|-------|
| Required reviewers | At least 1 core-team member |
| Deployment branches | Tags only: `v*` |
| Purpose | Gates the GitHub Release publish job |

### `pypi` (conditional — only if publishing to PyPI)

| Setting | Value |
|---------|-------|
| Required reviewers | At least 1 core-team member |
| Deployment branches | Tags only: `v*` |
| Purpose | Gates PyPI Trusted Publishing |

After creating environments, uncomment the `environment: release` line
in `.github/workflows/release.yml`.

---

## 5. PyPI Trusted Publishing (Conditional)

Skip this section if no packages are published to PyPI.

1. Go to <https://pypi.org/manage/account/publishing/>.
2. Add a new Trusted Publisher:
   - **Repository owner**: `dibaso-GmbH`
   - **Repository name**: `dibaso-core`
   - **Workflow file**: `release.yml`
   - **Environment**: `pypi`
3. The release workflow's publish job uses OIDC — no static API tokens needed.

---

## 6. Dependabot

### Activation

1. Go to **Settings → Code security → Dependabot**.
2. Enable **Dependabot alerts**.
3. Enable **Dependabot security updates**.
4. Enable **Dependabot version updates** (reads `.github/dependabot.yml`).
5. Enable **Dependency graph**.

### Policy

- GitHub Actions updates are **grouped** into single PRs (configured in
  `dependabot.yml`).
- **Auto-merge**: patch and minor updates that pass CI can be auto-merged.
  Configure this via branch protection auto-merge settings or a GitHub App.
- **Major updates**: require manual review.

---

## 7. CodeQL / Code Scanning

### Option A: Advanced Setup (current)

The repo includes `.github/workflows/codeql.yml` which runs CodeQL for
**Python** and **JavaScript/TypeScript** on push to main, PRs, and weekly.

### Option B: Default Setup

Alternatively, enable CodeQL via **Settings → Code security → Code scanning**
and use GitHub's default setup. If using default setup, you may remove the
`codeql.yml` workflow file.

### Language Coverage

- ✅ Python
- ✅ JavaScript / TypeScript
- ❌ Rust (not supported by CodeQL — consider `cargo audit` for Rust supply-chain checks)

---

## 8. CODEOWNERS

The `.github/CODEOWNERS` file defines ownership for review enforcement.
Rulesets must have **"Require code-owner review"** enabled for CODEOWNERS
to be enforced.

Update CODEOWNERS when:
- New top-level directories are added
- Team membership or ownership responsibilities change

---

## 9. Actions Permissions (Organization)

If the organization restricts which actions can be used:

1. Go to **Organization → Settings → Actions → General**.
2. Allow: **GitHub-authored actions** and **actions from verified creators**.
3. Optionally add specific repos/actions to the allowlist.

---

## 10. Artifact Attestation Verification

After a release, verify provenance locally:

```bash
gh attestation verify dist/dibaso-core-vX.Y.Z.zip --repo dibaso-GmbH/dibaso-core
```

This confirms the artifact was built by the release workflow in this repository.

---

## 11. GHCR (Container Registry)

When container publishing is added:

1. Confirm package visibility in **Organization → Packages**.
2. Set naming policy for published images.
3. Link packages to the repository for provenance.

---

## 12. Rotating / Removing Workflows

When removing or renaming a workflow:

1. Check if the workflow backs a required check (see [Required Checks](#2-required-checks)).
2. Update the ruleset **before** removing the workflow file.
3. Verify the merge queue still functions after the change.
4. Update this HOWTO document.
