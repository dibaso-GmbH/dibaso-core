#!/usr/bin/env python3
"""Security gate for .github/workflows/security.yml (plan 181 P0-S5), advisory phase.

Reads `<tool>.sarif` (or `<tool>.json` for actionlint) per expected tool from --reports,
fingerprints findings on the normalised source line (lockfile tools on rule + file; rule
ids lose their checkout-path prefix up to the first `rules.` segment),
compares them with --baseline, lists suppressions lacking a rule id or reason, counts
suppressions per rule, and writes the GitHub job summary. Findings never fail the job;
a missing or unreadable expected report does. --update-baseline stores the current set.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

LOCKFILE_TOOLS = {"osv"}
SUPPRESSION = re.compile(
    r"(?:#|//)\s*(nosemgrep|noqa)(?::\s*([\w.,\- ]+?))?(\s+(?:--|#)\s*\S.*)?\s*$"
)
CODE_GLOBS = ["*.py", "*.ts", "*.js", "*.svelte", "*.rs"]
RULE_PATH_PREFIX = re.compile(r"^(?:.*?\.)?rules\.")


def relative(uri: str, root: Path) -> str:
    path = Path(uri.removeprefix("file://"))
    return (
        str(path.relative_to(root))
        if path.is_absolute() and path.is_relative_to(root)
        else str(path)
    )


def fingerprint(tool: str, rule: str, uri: str, line: int, root: Path) -> str:
    key = ""
    if tool not in LOCKFILE_TOOLS:
        source = root / uri
        lines = source.read_text(errors="ignore").splitlines() if source.is_file() else []
        key = " ".join(lines[line - 1].split()) if 0 < line <= len(lines) else str(line)
    return hashlib.sha256(f"{tool}|{rule}|{uri}|{key}".encode()).hexdigest()[:16]


def finding(tool: str, rule: str, uri: str, line: int, message: str, root: Path) -> dict:
    return {
        "tool": tool,
        "rule": rule,
        "uri": uri,
        "line": line,
        "message": " ".join(message.split())[:140],
        "fp": fingerprint(tool, rule, uri, line, root),
    }


def read_report(path: Path, tool: str, root: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if path.suffix == ".json":
        return [
            finding(
                tool,
                d.get("kind", "actionlint"),
                relative(d["filepath"], root),
                int(d.get("line", 0)),
                d.get("message", ""),
                root,
            )
            for d in data
        ]
    found = []
    for run in data["runs"]:
        for res in run.get("results", []):
            loc = (res.get("locations") or [{}])[0].get("physicalLocation", {})
            found.append(
                finding(
                    tool,
                    RULE_PATH_PREFIX.sub("", res.get("ruleId", "unknown")),
                    relative(loc.get("artifactLocation", {}).get("uri", ""), root),
                    int(loc.get("region", {}).get("startLine", 0)),
                    (res.get("message") or {}).get("text", ""),
                    root,
                )
            )
    return found


def suppressions(root: Path) -> tuple[list[str], Counter]:
    files = subprocess.run(
        ["git", "ls-files", *CODE_GLOBS], cwd=root, capture_output=True, text=True, check=True
    ).stdout.split()
    bare, per_rule = [], Counter()
    for name in (f for f in files if not f.startswith(".semgrep/")):
        for number, text in enumerate((root / name).read_text(errors="ignore").splitlines(), 1):
            match = SUPPRESSION.search(text)
            if not match:
                continue
            kind, ids, reason = match.groups()
            rules = [r for r in re.split(r"[,\s]+", ids or "") if r]
            security = kind == "nosemgrep" or any(re.fullmatch(r"S\d+", r) for r in rules)
            if not rules or (security and not reason):
                bare.append(f"{name}:{number}")
            per_rule.update(r for r in rules if kind == "nosemgrep" or r.startswith("S"))
    return bare, per_rule


def summary(
    findings: list[dict], new: list[dict], missing: list[str], bare: list[str], per_rule: Counter
) -> str:
    lines = [
        "## Security scan (advisory)",
        "",
        f"Findings: **{len(findings)}**, not in baseline: **{len(new)}**",
        "",
        "| Tool | Findings |",
        "| --- | --- |",
    ]
    lines += [
        f"| {tool} | {count} |"
        for tool, count in sorted(Counter(f["tool"] for f in findings).items())
    ]
    if missing:
        lines += [
            "",
            "### Missing or unreadable reports (job fails)",
            *[f"- `{m}`" for m in missing],
        ]
    if new:
        lines += [
            "",
            "### Not in baseline (first 50)",
            "| Tool | Rule | Location | Message |",
            "| --- | --- | --- | --- |",
        ]
        lines += [
            f"| {f['tool']} | `{f['rule']}` | `{f['uri']}:{f['line']}` | {f['message']} |"
            for f in new[:50]
        ]
    if bare:
        lines += ["", "### Suppressions without rule id or reason", *[f"- `{b}`" for b in bare]]
    if per_rule:
        lines += [
            "",
            "### Suppressions per rule",
            *[f"- `{r}`: {n}" for r, n in per_rule.most_common()],
        ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--expected", nargs="+", required=True)
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()
    root = Path.cwd().resolve()

    findings, missing = [], []
    for tool in args.expected:
        path = next(
            (
                p
                for p in (args.reports / f"{tool}.sarif", args.reports / f"{tool}.json")
                if p.is_file()
            ),
            None,
        )
        try:
            findings += read_report(path, tool, root) if path else []
        except TypeError, OSError, ValueError, KeyError:
            path = None
        if path is None:
            missing.append(tool)

    if args.update_baseline:
        args.baseline.parent.mkdir(parents=True, exist_ok=True)
        args.baseline.write_text(
            json.dumps({"fingerprints": sorted({f["fp"] for f in findings})}, indent=2) + "\n"
        )
    known = (
        set(json.loads(args.baseline.read_text())["fingerprints"])
        if args.baseline.is_file()
        else set()
    )
    new = [f for f in findings if f["fp"] not in known]
    bare, per_rule = suppressions(root)

    text = summary(findings, new, missing, bare, per_rule)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(text)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
