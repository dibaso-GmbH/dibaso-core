"""Load and validate the swarm configuration YAML."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


# ---------------------------------------------------------------------------
# Config data models
# ---------------------------------------------------------------------------

@dataclass
class SpecialistRole:
    role_id: str
    title: str
    mandate: str
    run_order: str  # "preflight" | "domain"
    target_files: list[str] = field(default_factory=list)
    tool_extraction_focus: list[str] = field(default_factory=list)
    implemented_focus: list[str] = field(default_factory=list)
    planned_focus: list[str] = field(default_factory=list)
    # Optional fields that some roles have
    outputs: list[str] = field(default_factory=list)
    forbidden_actions: list[str] = field(default_factory=list)
    internal_only_do_not_extract: list[str] = field(default_factory=list)
    violation_detection: list[str] = field(default_factory=list)
    classification_outputs: list[str] = field(default_factory=list)
    # Per-role function name exclusions — skip functions unrelated to this role's domain
    exclude_names: list[str] = field(default_factory=list)


@dataclass
class ExtractionPolicy:
    extract_only: list[str] = field(default_factory=list)
    never_extract: list[str] = field(default_factory=list)
    require_human_confirmation: list[str] = field(default_factory=list)


@dataclass
class CliScriptEntry:
    """A manually declared CLI script from the static manifest."""
    name: str
    path: str
    description: str
    language: str  # "python" | "shell"
    parameters: list[dict[str, str]] = field(default_factory=list)


@dataclass
class NamingRule:
    term: str
    usage: str


@dataclass
class SwarmConfig:
    """Parsed swarm configuration."""
    name: str
    version: str
    description: str
    specialist_roles: list[SpecialistRole] = field(default_factory=list)
    extraction_policy: ExtractionPolicy = field(default_factory=ExtractionPolicy)
    naming_rules: list[NamingRule] = field(default_factory=list)
    tool_naming_pattern: str = "<role_id>__<function_name>"
    source_priority: list[dict[str, Any]] = field(default_factory=list)
    phase_labels: list[dict[str, str]] = field(default_factory=list)
    current_phase_status: dict[str, str] = field(default_factory=dict)
    scope_definitions: list[dict[str, Any]] = field(default_factory=list)
    stop_conditions: list[str] = field(default_factory=list)
    cli_scripts: list[CliScriptEntry] = field(default_factory=list)


def _parse_role(raw: dict[str, Any]) -> SpecialistRole:
    return SpecialistRole(
        role_id=raw["role_id"],
        title=raw.get("title", ""),
        mandate=raw.get("mandate", ""),
        run_order=raw.get("run_order", "domain"),
        target_files=raw.get("target_files", []),
        tool_extraction_focus=raw.get("tool_extraction_focus", []),
        implemented_focus=raw.get("implemented_focus", []),
        planned_focus=raw.get("planned_focus", []),
        outputs=raw.get("outputs", []),
        forbidden_actions=raw.get("forbidden_actions", []),
        internal_only_do_not_extract=raw.get("internal_only_do_not_extract", []),
        violation_detection=raw.get("violation_detection", []),
        classification_outputs=raw.get("classification_outputs", []),
        exclude_names=raw.get("exclude_names", []),
    )


def load_config(config_path: Path) -> SwarmConfig:
    """Load and parse the swarm YAML configuration."""
    with open(config_path) as fh:
        raw = yaml.safe_load(fh)

    system = raw["agent_system"]
    ctx = system.get("context", {})

    # Specialist roles
    roles = [_parse_role(r) for r in system.get("specialist_roles", [])]

    # Extraction policy
    ep_raw = system.get("extraction_policy", {})
    extraction_policy = ExtractionPolicy(
        extract_only=ep_raw.get("extract_only", []),
        never_extract=ep_raw.get("never_extract", []),
        require_human_confirmation=ep_raw.get("require_human_confirmation", []),
    )

    # Naming taxonomy
    nt_raw = system.get("naming_taxonomy", {})
    naming_rules = [
        NamingRule(term=r["term"], usage=r["usage"])
        for r in nt_raw.get("rules", [])
    ]

    # Source priority
    sp_raw = system.get("source_priority", {})
    source_priority = sp_raw.get("order", [])

    # Phase model
    pm_raw = system.get("phase_model", {})
    phase_labels = pm_raw.get("phase_labels", [])
    current_phase_status = pm_raw.get("current_phase_status", {})

    # Scope classification
    sc_raw = system.get("scope_classification", {})
    scope_definitions = sc_raw.get("scopes", [])

    # CLI scripts manifest
    cli_scripts_raw = system.get("cli_scripts", [])
    cli_scripts = [
        CliScriptEntry(
            name=entry["name"],
            path=entry["path"],
            description=entry.get("description", ""),
            language=entry.get("language", "python"),
            parameters=entry.get("parameters", []),
        )
        for entry in cli_scripts_raw
    ]

    return SwarmConfig(
        name=system.get("name", ""),
        version=system.get("version", ""),
        description=system.get("description", ""),
        specialist_roles=roles,
        extraction_policy=extraction_policy,
        naming_rules=naming_rules,
        tool_naming_pattern=nt_raw.get("tool_naming_pattern", "<role_id>__<function_name>"),
        source_priority=source_priority,
        phase_labels=phase_labels,
        current_phase_status=current_phase_status,
        scope_definitions=scope_definitions,
        stop_conditions=system.get("stop_conditions", []),
        cli_scripts=cli_scripts,
    )
