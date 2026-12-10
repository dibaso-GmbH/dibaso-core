#!/.venv/bin/python3
"""Generate README_INDEX.md (or AGENT_CHECKLIST_INDEX.md with --checklists); --check fails when it is stale."""

import argparse
import re
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

EXCLUDED_DIRS = {
    ".claude",
    ".git",
    ".venv",
    "node_modules",
    ".svelte-kit",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
}
GROUPS = {
    "apps": "Apps",
    "libs": "Libs",
    "packages": "Packages",
    "infra": "Infra",
    "examples": "Examples",
    "docs": "Docs",
    "tests": "Tests",
    "crates": "Crates",
    "docker": "Docker",
    "compose": "Compose",
    "scripts": "Scripts",
    "wasm": "Wasm",
}
ORDER = ["Root", *GROUPS.values(), "Other"]
USE_CASES = {
    "apps": "component/service guide with responsibilities, local usage, and related docs",
    "libs": "shared library guide describing abstractions and intended consumers",
    "packages": "frontend package guide describing contracts, rendering, and integration boundaries",
    "examples": "public example or extension package guide showing generated artifacts and intended usage",
    "infra": "infrastructure/operator guide for local stack components and runtime support",
    "docs": "documentation index or thematic guide for architecture, testing, examples, or agents",
    "tests": "test-scope guide describing what this test area covers",
    "crates": "Rust workspace/crate guide for low-level performance or bindings components",
    "docker": "runtime/build environment documentation",
    "compose": "local deployment instructions for the multi-service stack",
    "scripts": "utility script index and usage guide",
    "wasm": "Wasm/skills design-space documentation",
}
REQUIRED_LABELS = {
    "audience": "Audience",
    "last_reviewed": "Last reviewed",
    "has_purpose": "Purpose section",
    "has_related_docs": "Related docs / See also",
}
MODES = {
    False: (
        "README.md",
        "README Index",
        "This file indexes all `README.md` files in the repository and summarizes what each one contains so humans and agents can quickly understand how the repo is documented.",
    ),
    True: (
        "AGENT_CHECKLIST.md",
        "AGENT_CHECKLIST Index",
        "This file indexes all `AGENT_CHECKLIST.md` files in the repository and summarizes what each one contains so agents can quickly locate the right checklist for a given component.",
    ),
}


def _strip_bold_prefix(text: str) -> str:
    return re.sub(r"^\*\*[^*]+:\*\*\s*", "", text)


def extract_metadata(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    stripped = [line.strip() for line in lines]
    meta = {"title": next((s[2:].strip() for s in stripped if s.startswith("# ")), "")}
    for key, label in (("audience", "Audience"), ("last_reviewed", "Last reviewed")):
        found = [
            m.group(1).strip()
            for line in lines[:30]
            if (m := re.search(rf"\*\*{label}:\*\*\s*(.+)", line))
        ]
        meta[key] = found[-1] if found else ""
    sections = [s[3:].strip() for s in stripped if s.startswith("## ")]
    meta["sections"] = sections
    meta["has_purpose"] = any(h.lower() == "purpose" for h in sections)
    meta["has_related_docs"] = any(h.lower() in ("related docs", "see also") for h in sections)

    purpose: list[str] = []
    if "## Purpose" in stripped:
        for s in stripped[stripped.index("## Purpose") + 1 :]:
            if s == "## Purpose":
                continue
            if s.startswith("## "):
                break
            if s and not s.startswith(("```", ">")):
                purpose.append(s)

    paragraphs: list[str] = []
    current: list[str] = []
    for s in [*stripped, ""]:
        if s.startswith("#") or s.startswith(("**Audience:**", "**Last reviewed:**")):
            continue
        if s and not s.startswith(("```", ">")):
            current.append(s)
        elif current:
            paragraphs.append(" ".join(current).strip())
            current = []
    summary = " ".join(purpose[:3]).strip() or next(iter(paragraphs), "")
    meta["summary"] = _strip_bold_prefix(summary)
    return meta


def _entry(rel: Path, meta: dict) -> list[str]:
    link = rel.as_posix()
    out = [
        f"\n### [{link}]({link})\n",
        f"- **Title:** {meta['title'] or '(missing H1 title)'}\n",
        f"- **Audience:** {meta['audience'] or '⚠ missing'}\n",
        f"- **Last reviewed:** {meta['last_reviewed'] or '⚠ missing'}\n",
    ]
    if meta["summary"]:
        out.append(f"- **Summary:** {meta['summary']}\n")
    if not meta["has_purpose"]:
        out.append("- **Purpose section:** ⚠ missing\n")
    if meta["sections"]:
        more = ", …" if len(meta["sections"]) > 6 else ""
        out.append(f"- **Key sections:** {', '.join(meta['sections'][:6])}{more}\n")
    use_case = (
        "repo entry point and high-level product/framework overview"
        if link == "README.md"
        else USE_CASES.get(
            rel.parts[0] if len(rel.parts) > 1 else "", "documentation for this repository area"
        )
    )
    out.append(f"- **Use this file for:** {use_case}\n")
    return out


def generate_index(root: Path, target: str, title: str, description: str) -> tuple[str, list[dict]]:
    """Return (markdown, compliance issues)."""
    targets = [
        p.relative_to(root)
        for p in sorted(root.rglob(target))
        if not any(part in EXCLUDED_DIRS for part in p.relative_to(root).parts)
    ]
    grouped: dict[str, list[Path]] = defaultdict(list)
    for rel in targets:
        grouped["Root" if len(rel.parts) == 1 else GROUPS.get(rel.parts[0], "Other")].append(rel)

    out = [
        f"# {title}\n\n",
        f"{description}\n\n",
        f"**Generated:** {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}\n\n",
        "## Maintenance contract\n\n",
        "- Treat this file as a **generated artifact**.\n",
        f"- Regenerate it whenever a `{target}` is added, removed, renamed, or materially changed.\n",
        "- Recommended repo implementation: run this generator in a pre-commit hook and in CI, and fail the build if the generated file differs from the checked-in copy.\n",
    ]
    if target == "README.md":
        out.append(
            "- Prefer a small, consistent metadata block in every README: `Audience`, `Last reviewed`, `Purpose`, `Responsibilities / What lives here`, `Related docs`, and `Phase relevance` where applicable.\n"
        )
    out.append(f"\n**Indexed {target} count:** {len(targets)}\n")

    issues: list[dict] = []
    for group in ORDER:
        if group not in grouped:
            continue
        out.append(f"\n## {group}\n")
        examples = group == "Examples"
        subfolders: dict[str, list[Path]] = defaultdict(list)
        for rel in grouped[group]:
            if examples and len(rel.parts) > 3:
                subfolders[rel.parts[1]].append(rel)
        for rel in grouped[group]:
            if examples and len(rel.parts) > 3:
                continue
            meta = extract_metadata(root / rel)
            out += _entry(rel, meta)
            issues += [
                {"file": rel.as_posix(), "label": label}
                for key, label in REQUIRED_LABELS.items()
                if not meta[key]
            ]
            subs = examples and subfolders.get(rel.parts[1])
            if subs:
                names = ", ".join(sorted({p.parts[2] for p in subs}))
                out.append(
                    f"\n  <details><summary>{len(subs)} subfolder README(s): {names}</summary>\n\n"
                )
                out += [f"  - [{p.as_posix()}]({p.as_posix()})\n" for p in subs]
                out.append("\n  </details>\n")

    out.append("\n## Metadata compliance\n\n")
    if not issues:
        out.append(f"All {len(targets)} files have the required metadata fields. ✅\n")
    else:
        by_file: dict[str, list[str]] = defaultdict(list)
        for issue in issues:
            by_file[issue["file"]].append(issue["label"])
        out += [
            f"**{len(by_file)} file(s)** are missing one or more recommended metadata fields:\n\n",
            "| File | Missing |\n",
            "|------|--------|\n",
            *(f"| [{f}]({f}) | {', '.join(by_file[f])} |\n" for f in sorted(by_file)),
            "\n",
        ]
    out += [
        "## Suggested automation\n\n",
        "1. Add this script as `scripts/generate_readme_index.py`.\n",
        "2. Check the generated output into the repository root as `README_INDEX.md`.\n",
        "3. Run it from a `pre-commit` hook so changes are caught before review.\n",
        "4. Run it again in CI and fail if `git diff --exit-code` shows the index is stale.\n",
        "5. If you later publish docs with MkDocs, add the generated index to your navigation so it is discoverable from the docs homepage.\n",
    ]
    return "".join(out), issues


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", type=Path, help="Repository root")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output markdown file")
    parser.add_argument("--checklists", action="store_true", help="Index AGENT_CHECKLIST.md files.")
    parser.add_argument("--check", action="store_true", help="Exit 1 if the output file is stale.")
    args = parser.parse_args()
    content, issues = generate_index(args.root, *MODES[args.checklists])

    if args.check:
        regenerate = f"   python3 scripts/generate_readme_index.py {args.root} -o {args.output}"
        if not args.output.exists():
            print(f"❌ {args.output} does not exist. Generate with:\n{regenerate}")
            sys.exit(1)
        timestamp = re.compile(r"\*\*Generated:\*\* .+\n")
        if timestamp.sub("", args.output.read_text(encoding="utf-8")) == timestamp.sub("", content):
            print(f"✅ {args.output} is up to date.")
            sys.exit(0)
        print(f"❌ {args.output} is stale. Regenerate with:\n{regenerate}")
        sys.exit(1)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    print(f"Wrote {args.output} ({len(content)} bytes)")
    if issues:
        affected = len({i["file"] for i in issues})
        print(
            f"⚠ {affected} file(s) have metadata compliance gaps — see the Metadata compliance section."
        )


if __name__ == "__main__":
    main()
