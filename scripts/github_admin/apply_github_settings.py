#!/usr/bin/env python3
"""Apply declarative GitHub repository settings (plan 181, Phase 0).

Reads ``phase0_settings.yaml`` (or ``--config``), compares it with the live
repository state via the authenticated GitHub CLI (``gh api``), and changes
only what differs. Run it as a repository admin.

    .venv/bin/python3 scripts/github_admin/apply_github_settings.py            # dry run
    .venv/bin/python3 scripts/github_admin/apply_github_settings.py --apply
    .venv/bin/python3 scripts/github_admin/apply_github_settings.py --apply --ruleset

Safety guarantees (AGENTS.md Rule 0 "no GitHub delete actions, ever"):
  * HTTP DELETE is impossible: ``gh_api`` refuses every method outside GET/PUT/POST/PATCH.
  * Nothing is removed: variables are only created/updated; rulesets are only
    created, never edited or deleted. An existing ruleset with the same name is
    reported and left untouched.
  * The ruleset is created only with ``--ruleset`` AND when the latest ``ci``
    workflow run on the default branch succeeded AND every required check
    context exists on that commit.

Exit codes: 0 = done / nothing to do, 1 = a step failed or was refused,
2 = configuration or environment error.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG = Path(__file__).with_name("phase0_settings.yaml")
ALLOWED_METHODS = frozenset({"GET", "PUT", "POST", "PATCH"})  # never DELETE (Rule 0)
CI_WORKFLOW_FILE = "ci.yml"


class Runner:
    def __init__(self, repo: str, apply: bool) -> None:
        self.repo = repo
        self.apply = apply
        self.failures: list[str] = []

    # ── GitHub API ──────────────────────────────────────────────────────────
    def gh_api(self, method: str, path: str, body: dict | None = None) -> tuple[int, Any]:
        """Call ``gh api``. Returns (status, data); status 200 means success."""
        if method not in ALLOWED_METHODS:
            raise SystemExit(f"refusing HTTP {method} {path}: AGENTS.md Rule 0 forbids deletes")
        cmd = [
            "gh",
            "api",
            "--method",
            method,
            "-H",
            "Accept: application/vnd.github+json",
            "-H",
            "X-GitHub-Api-Version: 2022-11-28",
            path,
        ]
        stdin = None
        if body is not None:
            cmd += ["--input", "-"]
            stdin = json.dumps(body)
        proc = subprocess.run(cmd, input=stdin, capture_output=True, text=True, check=False)
        if proc.returncode == 0:
            out = proc.stdout.strip()
            return 200, (json.loads(out) if out else None)
        match = re.search(r"\(HTTP (\d{3})\)", proc.stderr)
        return (int(match.group(1)) if match else -1), proc.stderr.strip()

    def change(self, section: str, what: str, method: str, path: str, body: dict | None) -> None:
        """Print a pending change and perform it when --apply is set."""
        verb = "APPLY" if self.apply else "WOULD"
        payload = f" {json.dumps(body)}" if body is not None else ""
        print(f"  [{section}] {verb} {method} {path}{payload}  # {what}")
        if not self.apply:
            return
        status, data = self.gh_api(method, path, body)
        if status != 200:
            self.fail(section, f"{method} {path} failed: {data}")

    def fail(self, section: str, message: str) -> None:
        print(f"  [{section}] ERROR {message}")
        self.failures.append(f"{section}: {message}")

    # ── 1. Actions ──────────────────────────────────────────────────────────
    def actions(self, cfg: dict) -> None:
        base = f"/repos/{self.repo}/actions/permissions"
        status, cur = self.gh_api("GET", base)
        if status != 200:
            return self.fail("actions", f"cannot read {base}: {cur}")
        want = {"enabled": bool(cfg["enabled"])}
        if want["enabled"]:
            want["allowed_actions"] = cfg["allowed_actions"]
        have = {k: cur.get(k) for k in want}
        if have != want:
            self.change("actions", f"{have} -> {want}", "PUT", base, want)
        else:
            print(f"  [actions] ok {have}")

        wf = f"{base}/workflow"
        status, cur = self.gh_api("GET", wf)
        want = {
            "default_workflow_permissions": cfg["default_workflow_permissions"],
            "can_approve_pull_request_reviews": bool(cfg["can_approve_pull_request_reviews"]),
        }
        if status != 200:
            # Usually readable even while Actions is off; if not, set it after enabling.
            print(f"  [actions] note: cannot read {wf} yet (HTTP {status}); will set it")
            self.change("actions", f"workflow permissions -> {want}", "PUT", wf, want)
            return None
        have = {k: cur.get(k) for k in want}
        if have != want:
            self.change("actions", f"workflow permissions {have} -> {want}", "PUT", wf, want)
        else:
            print(f"  [actions] ok workflow permissions {have}")
        return None

    # ── 2. Security (Dependabot) ────────────────────────────────────────────
    def security(self, cfg: dict) -> None:
        va = f"/repos/{self.repo}/vulnerability-alerts"
        if cfg.get("vulnerability_alerts"):
            status, data = self.gh_api("GET", va)  # 204 (-> 200 here) enabled, 404 disabled
            if status == 200:
                print("  [security] ok Dependabot alerts enabled")
            elif status == 404:
                self.change("security", "enable Dependabot alerts", "PUT", va, None)
            else:
                self.fail("security", f"cannot read {va}: {data}")
        asf = f"/repos/{self.repo}/automated-security-fixes"
        if cfg.get("automated_security_fixes"):
            status, data = self.gh_api("GET", asf)
            enabled = status == 200 and isinstance(data, dict) and data.get("enabled")
            if enabled:
                print("  [security] ok Dependabot security updates enabled")
            elif status in (200, 404):
                self.change("security", "enable Dependabot security updates", "PUT", asf, None)
            else:
                self.fail("security", f"cannot read {asf}: {data}")

    # ── Variables (create/update only) ──────────────────────────────────────
    def variables(self, cfg: dict) -> None:
        for name, value in (cfg or {}).items():
            path = f"/repos/{self.repo}/actions/variables/{name}"
            status, cur = self.gh_api("GET", path)
            body = {"name": name, "value": str(value)}
            if status == 404:
                self.change(
                    "variables",
                    f"create {name}",
                    "POST",
                    f"/repos/{self.repo}/actions/variables",
                    body,
                )
            elif status == 200 and cur.get("value") != str(value):
                self.change("variables", f"update {name}", "PATCH", path, body)
            elif status == 200:
                print(f"  [variables] ok {name}={value}")
            else:
                self.fail("variables", f"cannot read {name}: {cur}")

    # ── 3. Ruleset (create-only, CI-gated) ──────────────────────────────────
    def ruleset(self, cfg: dict) -> None:
        status, existing = self.gh_api("GET", f"/repos/{self.repo}/rulesets?per_page=100")
        if status != 200:
            return self.fail("ruleset", f"cannot list rulesets: {existing}")
        for rs in existing or []:
            if rs.get("name") == cfg["name"]:
                print(
                    f"  [ruleset] exists: '{cfg['name']}' (id {rs.get('id')}). Not modified: "
                    "editing/removing rulesets needs explicit user approval (AGENTS.md)."
                )
                return None

        status, repo = self.gh_api("GET", f"/repos/{self.repo}")
        if status != 200:
            return self.fail("ruleset", f"cannot read repository: {repo}")
        branch = repo["default_branch"]
        runs_path = (
            f"/repos/{self.repo}/actions/workflows/{CI_WORKFLOW_FILE}/runs"
            f"?branch={branch}&per_page=1"
        )
        status, runs = self.gh_api("GET", runs_path)
        run_list = ((runs or {}).get("workflow_runs") or []) if status == 200 else []
        latest = run_list[0] if run_list else None
        if not latest or latest.get("conclusion") != "success":
            state = f"{latest.get('status')}/{latest.get('conclusion')}" if latest else "no runs"
            return self.fail(
                "ruleset",
                f"refused: latest {CI_WORKFLOW_FILE} run on {branch} "
                f"is not green ({state}). AGENTS.md grant (c).",
            )

        contexts = list(cfg["required_status_checks"]["contexts"])
        status, checks = self.gh_api(
            "GET", f"/repos/{self.repo}/commits/{latest['head_sha']}/check-runs?per_page=100"
        )
        names = (
            {c["name"] for c in (checks or {}).get("check_runs", [])} if status == 200 else set()
        )
        missing = [c for c in contexts if c not in names]
        if missing:
            return self.fail(
                "ruleset",
                f"refused: required contexts not found on "
                f"{latest['head_sha'][:7]}: {missing}. Seen: {sorted(names)}",
            )

        pr = cfg["pull_request"]
        rules: list[dict] = [
            {
                "type": "pull_request",
                "parameters": {
                    "required_approving_review_count": int(pr["required_approving_review_count"]),
                    "dismiss_stale_reviews_on_push": bool(pr["dismiss_stale_reviews_on_push"]),
                    "require_code_owner_review": bool(pr["require_code_owner_review"]),
                    "require_last_push_approval": bool(pr["require_last_push_approval"]),
                    "required_review_thread_resolution": bool(
                        pr["required_review_thread_resolution"]
                    ),
                },
            },
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": bool(
                        cfg["required_status_checks"]["strict"]
                    ),
                    "required_status_checks": [{"context": c} for c in contexts],
                },
            },
        ]
        if cfg.get("block_force_push"):
            rules.append({"type": "non_fast_forward"})
        if cfg.get("block_deletion"):
            rules.append({"type": "deletion"})
        body = {
            "name": cfg["name"],
            "target": "branch",
            "enforcement": cfg["enforcement"],
            "conditions": {"ref_name": {"include": list(cfg["include_refs"]), "exclude": []}},
            "rules": rules,
            "bypass_actors": list(cfg.get("bypass") or []),
        }
        self.change(
            "ruleset", f"create '{cfg['name']}'", "POST", f"/repos/{self.repo}/rulesets", body
        )
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--apply", action="store_true", help="perform changes (default: dry run)")
    parser.add_argument("--ruleset", action="store_true", help="also create the ruleset (CI-gated)")
    args = parser.parse_args()

    if shutil.which("gh") is None:
        print("error: GitHub CLI `gh` not found", file=sys.stderr)
        return 2
    try:
        cfg = yaml.safe_load(args.config.read_text(encoding="utf-8"))
        repo = cfg["repository"]
    except (OSError, yaml.YAMLError, KeyError, TypeError) as exc:
        print(f"error: cannot read config {args.config}: {exc}", file=sys.stderr)
        return 2

    runner = Runner(repo, apply=args.apply)
    print(f"{'APPLY' if args.apply else 'DRY RUN'}: {repo} (config {args.config})")
    runner.actions(cfg["actions"])
    runner.security(cfg.get("security") or {})
    runner.variables(cfg.get("variables") or {})
    if args.ruleset:
        runner.ruleset(cfg["ruleset"])
    else:
        print("  [ruleset] skipped (pass --ruleset once CI on the default branch is green)")

    print("\nManual steps (no API / outside the agent grant):")
    for step in cfg.get("manual_steps") or []:
        print(f"  - {step}")

    if runner.failures:
        print(f"\n{len(runner.failures)} step(s) failed or were refused:")
        for f in runner.failures:
            print(f"  - {f}")
        return 1
    print(
        "\nDone." if args.apply else "\nDry run complete. Re-run with --apply to perform changes."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
