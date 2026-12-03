#!/.venv/bin/python3
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    ".svelte-kit",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
}

ORDER = [
    "Root",
    "Apps",
    "Libs",
    "Packages",
    "Infra",
    "Examples",
    "Docs",
    "Tests",
    "Crates",
    "Docker",
    "Compose",
    "Scripts",
    "Wasm",
    "Other",
]

REQUIRED_FIELDS = ["audience", "last_reviewed", "has_purpose", "has_related_docs"]
REQUIRED_LABELS = {
    "audience": "Audience",
    "last_reviewed": "Last reviewed",
    "has_purpose": "Purpose section",
    "has_related_docs": "Related docs / See also",
}

# Example subfolders are indexed as collapsed summaries instead of full entries
EXAMPLE_SUBFOLDER_DEPTH = 2  # examples/<name>/ is depth 2; deeper is subfolder


def is_excluded(path: Path) -> bool:
    return any(part in EXCLUDED_DIRS for part in path.parts)


def _strip_bold_prefix(text: str) -> str:
    """Remove leading **Label:** patterns from summary text."""
    return re.sub(r"^\*\*[^*]+:\*\*\s*", "", text)


def extract_metadata(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()
    title = ""
    audience = ""
    reviewed = ""
    summary = ""
    purpose_text = ""
    sections: list[str] = []
    has_purpose = False
    has_related_docs = False

    for line in lines:
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            break

    for line in lines[:30]:
        m = re.search(r"\*\*Audience:\*\*\s*(.+)", line)
        if m:
            audience = m.group(1).strip()
        m = re.search(r"\*\*Last reviewed:\*\*\s*(.+)", line)
        if m:
            reviewed = m.group(1).strip()

    for line in lines:
        s = line.strip()
        if s.startswith("## "):
            heading = s[3:].strip()
            sections.append(heading)
            if heading.lower() == "purpose":
                has_purpose = True
            if heading.lower() in ("related docs", "see also"):
                has_related_docs = True

    # Extract purpose section text if present
    in_purpose = False
    purpose_lines: list[str] = []
    for line in lines:
        s = line.strip()
        if s == "## Purpose":
            in_purpose = True
            continue
        if in_purpose:
            if s.startswith("## "):
                break
            if s and not s.startswith("```") and not s.startswith(">"):
                purpose_lines.append(s)
    if purpose_lines:
        purpose_text = " ".join(purpose_lines[:3]).strip()

    # Fallback: first meaningful paragraph
    paragraphs: list[str] = []
    current: list[str] = []
    skip_prefixes = ("**Audience:**", "**Last reviewed:**")

    for line in lines:
        s = line.strip()
        if not s:
            if current:
                paragraphs.append(" ".join(current).strip())
                current = []
            continue
        if s.startswith("#"):
            continue
        if any(s.startswith(p) for p in skip_prefixes):
            continue
        if s.startswith("```") or s.startswith(">"):
            if current:
                paragraphs.append(" ".join(current).strip())
                current = []
            continue
        current.append(s)
    if current:
        paragraphs.append(" ".join(current).strip())

    # Prefer purpose section text over first paragraph
    if purpose_text:
        summary = _strip_bold_prefix(purpose_text)
    else:
        for p in paragraphs:
            if p:
                summary = _strip_bold_prefix(p)
                break

    return {
        "title": title,
        "audience": audience,
        "last_reviewed": reviewed,
        "summary": summary,
        "sections": sections,
        "has_purpose": has_purpose,
        "has_related_docs": has_related_docs,
    }


def classify(rel: Path) -> str:
    if len(rel.parts) == 1:
        return "Root"
    head = rel.parts[0]
    mapping = {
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
    return mapping.get(head, "Other")


def is_example_subfolder(rel: Path) -> bool:
    """Return True if this is a subfolder README inside an example package."""
    return rel.parts[0] == "examples" and len(rel.parts) > EXAMPLE_SUBFOLDER_DEPTH + 1


def use_case_for(path: str) -> str:
    if path == "README.md":
        return "repo entry point and high-level product/framework overview"
    if path.startswith("apps/"):
        return "component/service guide with responsibilities, local usage, and related docs"
    if path.startswith("libs/"):
        return "shared library guide describing abstractions and intended consumers"
    if path.startswith("packages/"):
        return "frontend package guide describing contracts, rendering, and integration boundaries"
    if path.startswith("examples/"):
        return "public example or extension package guide showing generated artifacts and intended usage"
    if path.startswith("infra/"):
        return "infrastructure/operator guide for local stack components and runtime support"
    if path.startswith("docs/"):
        return (
            "documentation index or thematic guide for architecture, testing, examples, or agents"
        )
    if path.startswith("tests/"):
        return "test-scope guide describing what this test area covers"
    if path.startswith("crates/"):
        return "Rust workspace/crate guide for low-level performance or bindings components"
    if path.startswith("docker/"):
        return "runtime/build environment documentation"
    if path.startswith("compose/"):
        return "local deployment instructions for the multi-service stack"
    if path.startswith("scripts/"):
        return "utility script index and usage guide"
    if path.startswith("wasm/"):
        return "Wasm/skills design-space documentation"
    return "documentation for this repository area"


def _format_entry(rel: Path, meta: dict, root: Path) -> list[str]:
    """Format a single index entry as markdown lines."""
    out: list[str] = []
    link_path = rel.as_posix()
    out.append(f"\n### [{link_path}]({link_path})\n")
    out.append(f"- **Title:** {meta['title'] or '(missing H1 title)'}\n")
    if meta["audience"]:
        out.append(f"- **Audience:** {meta['audience']}\n")
    else:
        out.append("- **Audience:** ⚠ missing\n")
    if meta["last_reviewed"]:
        out.append(f"- **Last reviewed:** {meta['last_reviewed']}\n")
    else:
        out.append("- **Last reviewed:** ⚠ missing\n")
    if meta["summary"]:
        out.append(f"- **Summary:** {meta['summary']}\n")
    if not meta["has_purpose"]:
        out.append("- **Purpose section:** ⚠ missing\n")
    if meta["sections"]:
        top = ", ".join(meta["sections"][:6])
        if len(meta["sections"]) > 6:
            top += ", …"
        out.append(f"- **Key sections:** {top}\n")
    out.append(f"- **Use this file for:** {use_case_for(link_path)}\n")
    return out


def _format_collapsed_subfolders(
    example_name: str,
    subfolders: list[Path],
    root: Path,
) -> list[str]:
    """Format example subfolders as a collapsed summary."""
    out: list[str] = []
    subfolder_names = sorted({p.parts[2] for p in subfolders if len(p.parts) > 2})
    out.append(
        f"\n  <details><summary>{len(subfolders)} subfolder README(s): {', '.join(subfolder_names)}</summary>\n\n"
    )
    for rel in subfolders:
        link_path = rel.as_posix()
        out.append(f"  - [{link_path}]({link_path})\n")
    out.append("\n  </details>\n")
    return out


def generate_index(
    root: Path,
    target_filename: str = "README.md",
    title: str = "README Index",
    description: str = "This file indexes all `README.md` files in the repository and summarizes what each one contains so humans and agents can quickly understand how the repo is documented.",
) -> tuple[str, list[dict]]:
    """Generate the index content and return (content, compliance_issues)."""
    targets = [
        p for p in sorted(root.rglob(target_filename)) if not is_excluded(p.relative_to(root))
    ]
    grouped: dict[str, list[Path]] = defaultdict(list)
    for p in targets:
        grouped[classify(p.relative_to(root))].append(p.relative_to(root))

    compliance_issues: list[dict] = []
    now_utc = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")

    out: list[str] = []
    out.append(f"# {title}\n\n")
    out.append(f"{description}\n\n")
    out.append(f"**Generated:** {now_utc}\n\n")
    out.append("## Maintenance contract\n\n")
    out.append("- Treat this file as a **generated artifact**.\n")
    out.append(
        f"- Regenerate it whenever a `{target_filename}` is added, removed, renamed, or materially changed.\n"
    )
    out.append(
        "- Recommended repo implementation: run this generator in a pre-commit hook and in CI, and fail the build if the generated file differs from the checked-in copy.\n"
    )
    if target_filename == "README.md":
        out.append(
            "- Prefer a small, consistent metadata block in every README: `Audience`, `Last reviewed`, `Purpose`, `Responsibilities / What lives here`, `Related docs`, and `Phase relevance` where applicable.\n"
        )
    out.append(f"\n**Indexed {target_filename} count:** {len(targets)}\n")

    for group in ORDER:
        if group not in grouped:
            continue
        out.append(f"\n## {group}\n")

        if group == "Examples":
            # Separate root-level example READMEs from subfolders
            example_roots: list[Path] = []
            example_subs: dict[str, list[Path]] = defaultdict(list)
            for rel in grouped[group]:
                if is_example_subfolder(rel):
                    example_name = rel.parts[1]
                    example_subs[example_name].append(rel)
                else:
                    example_roots.append(rel)

            for rel in example_roots:
                meta = extract_metadata(root / rel)
                out.extend(_format_entry(rel, meta, root))
                # Check compliance
                issues = _check_compliance(rel, meta)
                compliance_issues.extend(issues)
                # Append collapsed subfolders if any
                example_name = rel.parts[1] if len(rel.parts) > 1 else ""
                if example_name in example_subs:
                    out.extend(
                        _format_collapsed_subfolders(
                            example_name,
                            example_subs[example_name],
                            root,
                        )
                    )
        else:
            for rel in grouped[group]:
                meta = extract_metadata(root / rel)
                out.extend(_format_entry(rel, meta, root))
                issues = _check_compliance(rel, meta)
                compliance_issues.extend(issues)

    # Compliance report
    out.append("\n## Metadata compliance\n\n")
    if not compliance_issues:
        out.append(f"All {len(targets)} files have the required metadata fields. ✅\n")
    else:
        affected_files = sorted({i["file"] for i in compliance_issues})
        out.append(
            f"**{len(affected_files)} file(s)** are missing one or more recommended metadata fields:\n\n"
        )
        out.append("| File | Missing |\n")
        out.append("|------|--------|\n")
        by_file: dict[str, list[str]] = defaultdict(list)
        for i in compliance_issues:
            by_file[i["file"]].append(i["label"])
        for f in sorted(by_file):
            missing = ", ".join(by_file[f])
            out.append(f"| [{f}]({f}) | {missing} |\n")
        out.append("\n")

    # Suggested automation
    out.append("## Suggested automation\n\n")
    out.append("1. Add this script as `scripts/generate_readme_index.py`.\n")
    out.append("2. Check the generated output into the repository root as `README_INDEX.md`.\n")
    out.append("3. Run it from a `pre-commit` hook so changes are caught before review.\n")
    out.append(
        "4. Run it again in CI and fail if `git diff --exit-code` shows the index is stale.\n"
    )
    out.append(
        "5. If you later publish docs with MkDocs, add the generated index to your navigation so it is discoverable from the docs homepage.\n"
    )

    return "".join(out), compliance_issues


def _check_compliance(rel: Path, meta: dict) -> list[dict]:
    """Check a single file against the metadata standard."""
    issues: list[dict] = []
    path_str = rel.as_posix()
    if not meta["audience"]:
        issues.append({"file": path_str, "field": "audience", "label": REQUIRED_LABELS["audience"]})
    if not meta["last_reviewed"]:
        issues.append(
            {"file": path_str, "field": "last_reviewed", "label": REQUIRED_LABELS["last_reviewed"]}
        )
    if not meta["has_purpose"]:
        issues.append(
            {"file": path_str, "field": "has_purpose", "label": REQUIRED_LABELS["has_purpose"]}
        )
    if not meta["has_related_docs"]:
        issues.append(
            {
                "file": path_str,
                "field": "has_related_docs",
                "label": REQUIRED_LABELS["has_related_docs"],
            }
        )
    return issues


def generate_checklist_index(root: Path) -> tuple[str, list[dict]]:
    """Generate an index for AGENT_CHECKLIST.md files."""
    return generate_index(
        root,
        target_filename="AGENT_CHECKLIST.md",
        title="AGENT_CHECKLIST Index",
        description="This file indexes all `AGENT_CHECKLIST.md` files in the repository and summarizes what each one contains so agents can quickly locate the right checklist for a given component.",
    )


def main():
    parser = argparse.ArgumentParser(
        description="Generate an index of all README.md (or AGENT_CHECKLIST.md) files in a repository.",
    )
    parser.add_argument("root", type=Path, help="Repository root")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output markdown file")
    parser.add_argument(
        "--checklists",
        action="store_true",
        help="Index AGENT_CHECKLIST.md files instead of README.md files.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare generated output to the existing file and exit non-zero if they differ.",
    )
    args = parser.parse_args()

    if args.checklists:
        content, issues = generate_checklist_index(args.root)
    else:
        content, issues = generate_index(args.root)

    if args.check:
        if args.output.exists():
            existing = args.output.read_text(encoding="utf-8")

            # Strip the Generated: timestamp line for comparison since it changes every run
            def _strip_timestamp(text: str) -> str:
                return re.sub(r"\*\*Generated:\*\* .+\n", "", text)

            if _strip_timestamp(existing) == _strip_timestamp(content):
                print(f"✅ {args.output} is up to date.")
                sys.exit(0)
            else:
                print(f"❌ {args.output} is stale. Regenerate with:")
                print(f"   python3 scripts/generate_readme_index.py {args.root} -o {args.output}")
                sys.exit(1)
        else:
            print(f"❌ {args.output} does not exist. Generate with:")
            print(f"   python3 scripts/generate_readme_index.py {args.root} -o {args.output}")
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
