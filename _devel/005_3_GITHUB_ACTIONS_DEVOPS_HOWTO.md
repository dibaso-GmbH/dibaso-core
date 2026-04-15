# GitHub Actions / CI/CD / DevOps HOWTO for dibaso-core

This guide explains the **manual repository and organization setup** required to make dibaso-core state of the art for CI/CD, branch protection, releases, and supply-chain security.

It complements the machine-readable implementation plan:
- `github_actions_devops_state_of_the_art_v1`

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

### Main gaps
- no explicit `permissions:` blocks
- actions are referenced by mutable major tags
- no `merge_group` trigger for merge queue compatibility
- no `concurrency` controls
- no `timeout-minutes`
- no reusable workflows
- no CODEOWNERS in-repo
- no Dependabot config
- no Dependency Review workflow
- no CodeQL workflow
- no tag-triggered release/publish workflow
- no artifact attestations
- no documented GitHub rulesets / environment configuration

---

## 3. Create CODEOWNERS

Create:

- `.github/CODEOWNERS`

Recommended starting ownership map:

```text
# Root policy and docs
/README.md @dibaso/maintainers
/TECHNICAL_README.md @dibaso/maintainers
/ROADMAP.md @dibaso/maintainers
/docs/ @dibaso/maintainers

# CI / workflow policy
/.github/ @dibaso/maintainers
/scripts/ @dibaso/maintainers

# Core apps
/apps/core_api/ @dibaso/core
/apps/agent_api/ @dibaso/agents
/apps/mcp_server/ @dibaso/agents
/apps/ui_shell/ @dibaso/frontend
/apps/job_worker/ @dibaso/platform
/apps/enterprise_core_gateway/ @dibaso/platform
/apps/edge_gateway/ @dibaso/platform

# Shared libs
/libs/dibaso_common/ @dibaso/platform
/libs/dibaso_ai_runtime/ @dibaso/agents
/libs/dibaso_composition/ @dibaso/platform
/libs/dibaso_testkit/ @dibaso/platform
/libs/dibaso_examples/ @dibaso/examples
/libs/dibaso_query_contracts/ @dibaso/platform
/libs/dibaso_query_catalog/ @dibaso/platform
/libs/dibaso_query_introspection/ @dibaso/platform

# Frontend packages
/packages/ @dibaso/frontend

# Infra
/infra/ @dibaso/platform
/compose/ @dibaso/platform
/docker/ @dibaso/platform

# Rust
/crates/ @dibaso/rust
/libs/dibaso_rust_bindings/ @dibaso/rust
```

Adjust team names to your actual GitHub organization teams.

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

## 5. Add required status checks

Once workflows are stabilized, add required checks in the ruleset.

Recommended stable required checks:
- Python CI
- Frontend CI
- Security checks
- Release verification
- Integration tests

### Important
Required check names should be **stable**.  
If you refactor workflows/jobs, update the ruleset accordingly.

### GitHub quirk
Required status checks must have completed successfully in the repository recently in order to be selectable in branch protection/rulesets.

---

## 6. Add merge queue support

If you enable merge queue:

1. update required workflows to trigger on:
   - `pull_request`
   - `merge_group`

2. ensure required checks still report under the expected names

3. document this in the workflow comments and in the policy docs

Without `merge_group`, merge queue will not work properly with GitHub Actions required checks.

---

## 7. Configure environments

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
- `ghcr.io/<org>/dibaso-core-api`
- `ghcr.io/<org>/dibaso-agent-api`
- etc.

---

## 10. Artifact attestations

Enable build provenance for:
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

## 11. Dependabot

Create:
- `.github/dependabot.yml`

Recommended ecosystems:
- `github-actions`
- `pip`
- `npm`
- `cargo`
- `docker`

Recommended policy:
- weekly or biweekly updates
- separate grouping where sensible
- smaller update batches for core runtime dependencies

### Note
Dependabot-triggered workflows have restrictions; keep your workflows compatible with bot PRs.

---

## 12. Dependency Review

Add a workflow using the Dependency Review action on pull requests.

Use it to fail PRs that introduce:
- known vulnerabilities above a chosen severity
- optionally disallowed licenses or scopes

This is especially important for:
- GitHub Actions changes
- Python dependency updates
- frontend dependency changes

---

## 13. Code scanning / CodeQL

Enable GitHub CodeQL / code scanning.

### Simplest path
Use **default setup** if it works well for the repo.

### Advanced path
Use a committed workflow if you need more control.

At minimum, document which approach you chose.

---

## 14. Action pinning policy

All workflow actions should be pinned to **full-length SHAs**.

### Why
This is GitHub’s strongest immutability guidance for action references.

### Human maintenance rule
When updating an action:
1. verify the SHA belongs to the expected upstream action repository
2. record the human-readable tag/version in a comment if useful
3. let Dependabot raise PRs for SHA updates where possible

---

## 15. Least-privilege workflow permissions

Every workflow/job should explicitly set `permissions:`.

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

## 16. Concurrency and timeouts

Recommended:
- add `concurrency` groups so repeated pushes to the same branch/PR cancel older runs
- add `timeout-minutes` to every job

Example concurrency pattern:
```yaml
concurrency:
  group: ci-${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

Exception:
- do **not** cancel release publishing workflows once a publish step has begun

---

## 17. Reusable workflows

Move common logic into reusable workflows:
- Python CI
- Frontend CI
- Security checks
- Release build

Use `workflow_call` to invoke them.

This keeps:
- required checks stable
- policy centralized
- future repos easier to manage

---

## 18. Caching

### uv
Use uv’s cache directory for caching.  
You can determine it with `uv cache dir`.

### pnpm
Use setup-node cache support or explicit cache tied to:
- `pnpm-lock.yaml`

### Important
Do not cache `node_modules` by default.  
Prefer caching the package manager store.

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

## 20. Recommended rollout order

1. Add `CODEOWNERS`
2. Refactor workflows into reusable pieces
3. Add explicit permissions, concurrency, and timeouts
4. Add merge_group triggers
5. Add Dependabot + Dependency Review
6. Add CodeQL
7. Add release workflow
8. Add PyPI Trusted Publishing
9. Add artifact attestations
10. Configure rulesets and environments
11. Document everything in the HOWTO and root docs

---

## 21. Suggested docs to add/update

Add:
- `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`
- `docs/architecture/github_devops_policy.md`

Update:
- `README.md`
- `TECHNICAL_README.md`
- `ROADMAP.md`
- `SECURITY.md`
- `CHECKLIST_INDEX.md`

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

If you want, I can also turn this into:
- a **repo-integrated docs file** under `docs/development/`, or
- generate an **updated CI/CD plan YAML** that incorporates any preferences you have about PyPI publishing, GHCR naming, or whether you want merge queue enabled immediately.