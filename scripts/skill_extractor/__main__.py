#!/usr/bin/env python3
"""DibasoCore Skill Extractor Swarm — CLI entry point.

Usage:
    python -m scripts.skill_extractor [OPTIONS]

    # Run all domain specialists, emit OpenAI schemas
    python -m scripts.skill_extractor

    # Run a specific role
    python -m scripts.skill_extractor --role mcp_agent_workflow

    # Emit Anthropic schemas, include planned capabilities
    python -m scripts.skill_extractor --format anthropic_tool_schema --include-planned

    # Force preflight refresh
    python -m scripts.skill_extractor --force-preflight
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import yaml

from .component_catalog import generate_component_catalog
from .config import SwarmConfig, load_config
from .emitter import (
    build_report_dict,
    emit_formatted,
    emit_tool_schemas,
    write_output,
)
from .models import (
    ExtractionReport,
    FindingKind,
    Parameter,
    PolicyVerdict,
    RawFinding,
)
from .policy import apply_policy, classify_findings
from .preflight import run_preflight
from .prompt_catalog import generate_prompt_catalog
from .resource_catalog import generate_resource_catalog
from .scanner import resolve_target_files, scan_files
from .source_map import build_source_map

# Default paths relative to repo root
_DEFAULT_CONFIG = "scripts/skill_extractor/skill_extractor.yaml"
_DEFAULT_OUTPUT_DIR = "scripts/skill_extractor/extracted_skills"


def _find_repo_root() -> Path:
    """Walk up from CWD to find the repo root (contains pyproject.toml + Cargo.toml)."""
    candidate = Path.cwd()
    while candidate != candidate.parent:
        if (candidate / "pyproject.toml").exists() and (candidate / "Cargo.toml").exists():
            return candidate
        candidate = candidate.parent
    # Fallback to CWD
    return Path.cwd()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="skill_extractor",
        description="DibasoCore Skill Extractor Swarm — governed tool extraction pipeline",
    )
    parser.add_argument(
        "--config",
        type=str,
        default=None,
        help=f"Path to swarm YAML config (default: <repo>/{_DEFAULT_CONFIG})",
    )
    parser.add_argument(
        "--role",
        type=str,
        default=None,
        help="Run only a specific specialist role (by role_id). Default: all domain roles.",
    )
    parser.add_argument(
        "--format",
        type=str,
        default="openai_tool_schema",
        choices=["openai_tool_schema", "anthropic_tool_schema", "mcp_tool_descriptor"],
        help="Output schema format (default: openai_tool_schema)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help=f"Output directory (default: <repo>/{_DEFAULT_OUTPUT_DIR})",
    )
    parser.add_argument(
        "--include-planned",
        action="store_true",
        default=False,
        help="Include planned/future capabilities (flagged for review)",
    )
    parser.add_argument(
        "--force-preflight",
        action="store_true",
        default=False,
        help="Force preflight refresh (ignore cache)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output schemas to stdout as JSON instead of writing files",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Verbose output",
    )
    parser.add_argument(
        "--catalogs",
        type=str,
        default="all",
        help="Comma-separated catalog list: tools,components,resources,prompts,all (default: all)",
    )
    return parser.parse_args()


def _log(msg: str, verbose: bool = True) -> None:
    if verbose:
        print(msg, file=sys.stderr)


def main() -> int:
    args = _parse_args()
    repo_root = _find_repo_root()
    verbose = args.verbose

    # Parse catalogs flag
    if args.catalogs == "all":
        catalogs = {"tools", "components", "resources", "prompts"}
    else:
        catalogs = set(args.catalogs.split(","))

    # --- Load config ---
    config_path = Path(args.config) if args.config else repo_root / _DEFAULT_CONFIG
    if not config_path.exists():
        print(f"Error: config not found: {config_path}", file=sys.stderr)
        return 1

    _log(f"Loading config: {config_path}", verbose)
    config: SwarmConfig = load_config(config_path)
    _log(f"Swarm: {config.name} v{config.version}", verbose)
    _log(f"Roles: {len(config.specialist_roles)}", verbose)

    # --- Step 0: Preflight ---
    _log("Step 0: Running repo preflight...", verbose)
    repo_map = run_preflight(repo_root, force=args.force_preflight)
    _log(f"  Git HEAD: {repo_map.git_head[:12]}", verbose)
    _log(f"  Components: {len(repo_map.components)}", verbose)
    _log(f"  Phase status: {repo_map.phase_status}", verbose)
    _log(f"  Source docs: {len(repo_map.source_docs_loaded)}", verbose)

    # --- Step 1: Select roles ---
    if args.role:
        roles = [r for r in config.specialist_roles if r.role_id == args.role]
        if not roles:
            available = [r.role_id for r in config.specialist_roles]
            print(f"Error: unknown role {args.role!r}. Available: {available}", file=sys.stderr)
            return 1
    else:
        # Run all domain roles (skip preflight-only roles that don't extract)
        roles = [r for r in config.specialist_roles if r.run_order == "domain"]

    role_ids = [r.role_id for r in roles]
    _log(f"Step 1: Selected {len(roles)} roles: {role_ids}", verbose)

    # --- Step 2-3: Scan and extract ---
    all_findings = []
    all_files_scanned: list[str] = []

    for role in roles:
        _log(f"Step 2-3: Scanning for role '{role.role_id}'...", verbose)

        # Resolve target files
        files = resolve_target_files(
            role.target_files,
            repo_root,
            stale_exclusions=repo_map.stale_exclusions,
        )
        _log(f"  Files matched: {len(files)}", verbose)

        # Scan
        findings = scan_files(files, repo_root, role.role_id)
        _log(f"  Raw findings: {len(findings)}", verbose)

        # Per-role name exclusions (skip functions unrelated to this role's domain)
        if role.exclude_names:
            excluded = set(role.exclude_names)
            before = len(findings)
            findings = [f for f in findings if f.name not in excluded]
            dropped = before - len(findings)
            if dropped:
                _log(f"  Excluded {dropped} names by role exclude_names", verbose)

        all_findings.extend(findings)
        all_files_scanned.extend(str(f.relative_to(repo_root)) for f in files)

    # Deduplicate files scanned
    all_files_scanned = sorted(set(all_files_scanned))

    # --- Inject CLI script manifest entries ---
    if config.cli_scripts:
        _log(f"Injecting {len(config.cli_scripts)} CLI script manifest entries...", verbose)
        for entry in config.cli_scripts:
            params = [
                Parameter(
                    name=p["name"],
                    annotation=p.get("type", "string"),
                    default=p.get("default"),
                    description=p.get("description", ""),
                )
                for p in entry.parameters
            ]
            all_findings.append(
                RawFinding(
                    kind=FindingKind.CLI_SCRIPT,
                    name=entry.name,
                    source_file=entry.path,
                    line_number=1,
                    parameters=params,
                    docstring=entry.description,
                    role_id="cli_scripts",
                )
            )
            if entry.path not in all_files_scanned:
                all_files_scanned.append(entry.path)
        all_files_scanned.sort()

    # Deduplicate findings across roles — same function in same file extracted
    # by multiple roles should appear only once (keep first occurrence)
    seen_findings: set[tuple[str, str, int]] = set()
    deduped_findings = []
    dupes_removed = 0
    for f in all_findings:
        key = (f.name, f.source_file, f.line_number)
        if key not in seen_findings:
            seen_findings.add(key)
            deduped_findings.append(f)
        else:
            dupes_removed += 1
    all_findings = deduped_findings

    _log(
        f"Total raw findings: {len(all_findings)} (deduplicated, {dupes_removed} cross-role duplicates removed)",
        verbose,
    )
    _log(f"Total files scanned: {len(all_files_scanned)}", verbose)

    # --- Step 3: Apply policy ---
    _log("Step 3: Applying extraction policy...", verbose)
    policy_results = apply_policy(all_findings, config, include_planned=args.include_planned)

    allowed = [pr for pr in policy_results if pr.verdict == PolicyVerdict.ALLOW]
    rejected = [pr for pr in policy_results if pr.verdict == PolicyVerdict.REJECT]
    flagged_pr = [pr for pr in policy_results if pr.verdict == PolicyVerdict.FLAG_HUMAN_REVIEW]

    _log(f"  Allowed: {len(allowed)}", verbose)
    _log(f"  Rejected: {len(rejected)}", verbose)
    _log(f"  Flagged for review: {len(flagged_pr)}", verbose)

    # --- Step 4: Classify ---
    _log("Step 4: Classifying findings...", verbose)
    # Include flagged ones in classification (they pass through with flag)
    to_classify = [pr for pr in policy_results if pr.verdict != PolicyVerdict.REJECT]
    classified, _ = classify_findings(to_classify, repo_map)

    # Separate flagged from clean
    clean = [cf for cf in classified if cf.policy_verdict == PolicyVerdict.ALLOW]
    flagged = [cf for cf in classified if cf.policy_verdict == PolicyVerdict.FLAG_HUMAN_REVIEW]

    _log(f"  Classified (clean): {len(clean)}", verbose)
    _log(f"  Classified (flagged): {len(flagged)}", verbose)

    # --- Step 5: Emit schemas ---
    _log(f"Step 5: Emitting schemas ({args.format})...", verbose)
    schemas = emit_tool_schemas(clean + flagged, config.tool_naming_pattern)
    formatted = emit_formatted(schemas, args.format)

    # Build report
    phase_counter = Counter(cf.phase_status.value for cf in clean + flagged)
    scope_counter = Counter(cf.scope.value for cf in clean + flagged)
    confidence_counter = Counter(cf.confidence.value for cf in clean + flagged)

    report = ExtractionReport(
        roles_used=role_ids,
        files_scanned=all_files_scanned,
        tools_extracted=clean,
        tools_rejected=rejected,
        tools_flagged=flagged,
        schemas_emitted=schemas,
        phase_summary=dict(phase_counter),
        scope_summary=dict(scope_counter),
        confidence_summary=dict(confidence_counter),
        stale_excluded=repo_map.stale_exclusions,
    )

    report_dict = build_report_dict(report)

    # --- Step 6-8: Generate catalogs ---
    component_entries = []
    if "components" in catalogs:
        _log("Step 6: Generating component catalog...", verbose)
        component_entries = generate_component_catalog(repo_map, config, repo_root)
        _log(f"  Components: {len(component_entries)}", verbose)

    resource_entries = []
    if "resources" in catalogs:
        _log("Step 7: Generating resource catalog...", verbose)
        resource_entries = generate_resource_catalog(repo_root, config)
        _log(f"  Resources: {len(resource_entries)}", verbose)

    prompt_entries = []
    if "prompts" in catalogs:
        _log("Step 8: Generating prompt catalog...", verbose)
        known_tools = {s.name for s in schemas} if schemas else set()
        prompt_entries = generate_prompt_catalog(repo_root, known_tools)
        _log(f"  Prompts: {len(prompt_entries)}", verbose)

    # --- Build source map + version ---
    timestamp = datetime.now(UTC).isoformat()
    source_map_entries = build_source_map(
        clean + flagged,
        component_entries,
        resource_entries,
        prompt_entries,
        timestamp,
    )

    version_info = {
        "generation_timestamp": timestamp,
        "git_head": repo_map.git_head,
        "pipeline_version": config.version,
        "tool_count": len(schemas),
        "component_count": len(component_entries),
        "resource_count": len(resource_entries),
        "prompt_count": len(prompt_entries),
        "source_map_count": len(source_map_entries),
    }

    # Add catalog summary to report
    report_dict["catalog_summary"] = {
        "tools": len(schemas),
        "components": len(component_entries),
        "resources": len(resource_entries),
        "prompts": len(prompt_entries),
    }

    if args.json:
        # Output to stdout
        output: dict = {
            "tools": formatted,
            "report": report_dict,
        }
        if component_entries:
            output["component_catalog"] = [asdict(c) for c in component_entries]
        if resource_entries:
            output["resource_catalog"] = [asdict(r) for r in resource_entries]
        if prompt_entries:
            output["prompt_catalog"] = [asdict(p) for p in prompt_entries]
        if source_map_entries:
            output["source_map"] = [asdict(e) for e in source_map_entries]
        output["version"] = version_info
        json.dump(output, sys.stdout, indent=2)
        print()
    else:
        # Write to files
        output_dir = args.output_dir or str(repo_root / _DEFAULT_OUTPUT_DIR)
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        schemas_path, report_path = write_output(
            formatted,
            report_dict,
            output_dir,
            args.format,
        )
        _log(f"Schemas written to: {schemas_path}", True)
        _log(f"Report written to:  {report_path}", True)

        # Write catalog YAML files
        if component_entries:
            comp_path = out_path / "component_catalog.yaml"
            with open(comp_path, "w") as fh:
                yaml.dump(
                    [asdict(c) for c in component_entries],
                    fh,
                    default_flow_style=False,
                    sort_keys=False,
                    allow_unicode=True,
                )
            _log(f"Component catalog: {comp_path}", True)

        if resource_entries:
            res_path = out_path / "resource_catalog.yaml"
            with open(res_path, "w") as fh:
                yaml.dump(
                    [asdict(r) for r in resource_entries],
                    fh,
                    default_flow_style=False,
                    sort_keys=False,
                    allow_unicode=True,
                )
            _log(f"Resource catalog:  {res_path}", True)

        if prompt_entries:
            prompt_path = out_path / "prompt_catalog.yaml"
            with open(prompt_path, "w") as fh:
                yaml.dump(
                    [asdict(p) for p in prompt_entries],
                    fh,
                    default_flow_style=False,
                    sort_keys=False,
                    allow_unicode=True,
                )
            _log(f"Prompt catalog:    {prompt_path}", True)

        if source_map_entries:
            smap_path = out_path / "source_map.yaml"
            with open(smap_path, "w") as fh:
                yaml.dump(
                    [asdict(e) for e in source_map_entries],
                    fh,
                    default_flow_style=False,
                    sort_keys=False,
                    allow_unicode=True,
                )
            _log(f"Source map:        {smap_path}", True)

        version_path = out_path / "version.json"
        with open(version_path, "w") as fh:
            json.dump(version_info, fh, indent=2)
        _log(f"Version:           {version_path}", True)

    # Print summary
    _log("", True)
    _log("=== Extraction Summary ===", True)
    _log(f"Roles:      {len(role_ids)}", True)
    _log(f"Files:      {len(all_files_scanned)}", True)
    _log(f"Extracted:  {len(clean)} tools", True)
    _log(f"Flagged:    {len(flagged)} tools (require human review)", True)
    _log(f"Rejected:   {len(rejected)} findings", True)
    _log(f"Components: {len(component_entries)}", True)
    _log(f"Resources:  {len(resource_entries)}", True)
    _log(f"Prompts:    {len(prompt_entries)}", True)
    _log(f"Format:     {args.format}", True)

    if verbose and rejected:
        _log("", True)
        _log("--- Rejection reasons ---", True)
        reason_counter = Counter(pr.reject_reason for pr in rejected)
        for reason, count in reason_counter.most_common(10):
            _log(f"  [{count:3d}] {reason}", True)

    if verbose and flagged:
        _log("", True)
        _log("--- Flagged for human review ---", True)
        for cf in flagged:
            _log(f"  {cf.finding.name} ({cf.finding.source_file}) — {cf.reject_reason}", True)

    return 0


if __name__ == "__main__":
    sys.exit(main())
