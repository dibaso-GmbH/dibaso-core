"""Prompt catalog generator — indexes curated agent workflow prompts."""

from __future__ import annotations

from pathlib import Path

from .models import PromptCatalogEntry

# Workflow scope derivation from prompt_id prefix.
_SCOPE_PREFIXES: list[tuple[str, str]] = [
    ("add_customer_", "extension_authoring"),
    ("add_party_", "extension_authoring"),
    ("create_customer_", "bundle_authoring"),
    ("customer_master_data_", "customer_stewardship"),
]


def _read_first_paragraph(path: Path) -> str:
    """Extract first non-heading, non-empty paragraph from a markdown file."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    lines = text.split("\n")
    parts: list[str] = []
    past_heading = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if past_heading and parts:
                break
            continue
        if stripped.startswith("#"):
            past_heading = True
            continue
        past_heading = True
        parts.append(stripped)
    return " ".join(parts)[:300]


def _derive_workflow_scope(prompt_id: str) -> str:
    for prefix, scope in _SCOPE_PREFIXES:
        if prompt_id.startswith(prefix):
            return scope
    return "general"


def _find_tool_dependencies(text: str, known_tool_names: set[str]) -> list[str]:
    """Find mentions of known tool names in the prompt text."""
    text_lower = text.lower()
    found: list[str] = []
    for tool_name in sorted(known_tool_names):
        # Match the short name (part after __ in role__name patterns)
        short = tool_name.split("__")[-1] if "__" in tool_name else tool_name
        if short.lower() in text_lower:
            found.append(tool_name)
    return found


def generate_prompt_catalog(
    repo_root: Path,
    known_tool_names: set[str],
) -> list[PromptCatalogEntry]:
    """Generate a prompt catalog from docs/agents/examples/*.md files."""
    examples_dir = repo_root / "docs" / "agents" / "examples"
    if not examples_dir.is_dir():
        return []

    entries: list[PromptCatalogEntry] = []

    for p in sorted(examples_dir.glob("*.md")):
        if p.name == "README.md":
            continue

        # Derive prompt_id from filename: remove _prompt suffix and .md
        stem = p.stem
        if stem.endswith("_prompt"):
            stem = stem[: -len("_prompt")]
        prompt_id = stem

        purpose = _read_first_paragraph(p)
        try:
            full_text = p.read_text(encoding="utf-8")
        except OSError:
            full_text = ""

        deps = _find_tool_dependencies(full_text, known_tool_names)
        scope = _derive_workflow_scope(prompt_id)

        entries.append(
            PromptCatalogEntry(
                prompt_id=prompt_id,
                path=str(p.relative_to(repo_root)),
                purpose=purpose,
                depends_on_tools=deps,
                workflow_scope=scope,
            )
        )

    return sorted(entries, key=lambda e: e.prompt_id)
