"""Skill extractor CLI: scan the repo per specialist role and write tool schemas, report and catalogs.

python -m scripts.skill_extractor [--role ID] [--format FMT] [--include-planned]
    [--output-dir DIR] [--catalogs tools,components,resources,prompts|all] [--json] [--verbose]
"""

import argparse
import json
import sys
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import yaml

from .component_catalog import generate_component_catalog
from .emitter import FORMATS, emit_tool_schemas, format_schema
from .models import FindingKind, Parameter, PolicyVerdict, RawFinding
from .policy import classify
from .preflight import run_preflight
from .prompt_catalog import generate_prompt_catalog
from .resource_catalog import generate_resource_catalog
from .scanner import STALE_GLOBS, resolve_target_files, scan_files

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = REPO_ROOT / "scripts/skill_extractor/skill_extractor.yaml"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "scripts/skill_extractor/extracted_skills"


def _log(msg: str) -> None:
    print(msg, file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(prog="skill_extractor", description=__doc__.split("\n")[0])
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--role", help="Run one specialist role (default: all domain roles).")
    parser.add_argument("--format", default=FORMATS[0], choices=FORMATS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--include-planned", action="store_true", help="Flag future-phase work.")
    parser.add_argument("--json", action="store_true", help="Print everything to stdout.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--catalogs", default="all", help="tools,components,resources,prompts|all")
    args = parser.parse_args()
    vlog = _log if args.verbose else lambda _: None
    catalogs = (
        {"tools", "components", "resources", "prompts"}
        if args.catalogs == "all"
        else set(args.catalogs.split(","))
    )

    if not args.config.exists():
        _log(f"Error: config not found: {args.config}")
        return 1
    vlog(f"Loading config: {args.config}")
    config = yaml.safe_load(args.config.read_text())["agent_system"]
    all_roles = config.get("specialist_roles", [])
    vlog(f"Swarm: {config.get('name', '')} v{config.get('version', '')}")
    vlog(f"Roles: {len(all_roles)}")

    repo_map = run_preflight(REPO_ROOT)
    vlog(f"  Git HEAD: {repo_map.git_head[:12]}")
    vlog(f"  Components: {len(repo_map.components)}")

    roles = [
        r
        for r in all_roles
        if r["role_id"] == args.role or (not args.role and r.get("run_order", "domain") == "domain")
    ]
    if not roles:
        available = [r["role_id"] for r in all_roles]
        _log(f"Error: unknown role {args.role!r}. Available: {available}")
        return 1
    role_ids = [r["role_id"] for r in roles]
    vlog(f"Step 1: Selected {len(roles)} roles: {role_ids}")

    findings: list[RawFinding] = []
    files_scanned: set[str] = set()
    for role in roles:
        files = resolve_target_files(role.get("target_files", []), REPO_ROOT)
        excluded = set(role.get("exclude_names", []))
        found = scan_files(files, REPO_ROOT, role["role_id"])
        findings += [f for f in found if f.name not in excluded]
        files_scanned |= {str(f.relative_to(REPO_ROOT)) for f in files}
        vlog(f"Step 2-3: {role['role_id']}: {len(files)} files, {len(found)} raw findings")
    for entry in config.get("cli_scripts", []):
        params = [
            Parameter(
                p["name"], p.get("type", "string"), p.get("default"), p.get("description", "")
            )
            for p in entry.get("parameters", [])
        ]
        findings.append(
            RawFinding(
                FindingKind.CLI_SCRIPT,
                entry["name"],
                entry["path"],
                1,
                params,
                docstring=entry.get("description", ""),
                role_id="cli_scripts",
            )
        )
        files_scanned.add(entry["path"])
    unique: dict[tuple[str, str, int], RawFinding] = {}
    for f in findings:
        unique.setdefault((f.name, f.source_file, f.line_number), f)
    vlog(f"Total raw findings: {len(unique)} (deduplicated)")

    classified = classify(list(unique.values()), args.include_planned)
    by_verdict = {v: [cf for cf in classified if cf.policy_verdict == v] for v in PolicyVerdict}
    clean = by_verdict[PolicyVerdict.ALLOW]
    rejected = by_verdict[PolicyVerdict.REJECT]
    flagged = by_verdict[PolicyVerdict.FLAG_HUMAN_REVIEW]
    tools = clean + flagged
    schemas = emit_tool_schemas(
        tools,
        config.get("naming_taxonomy", {}).get("tool_naming_pattern", "<role_id>__<function_name>"),
    )
    formatted = [format_schema(s, args.format) for s in schemas]

    components = generate_component_catalog(repo_map, REPO_ROOT) if "components" in catalogs else []
    resources = generate_resource_catalog(REPO_ROOT) if "resources" in catalogs else []
    prompts = (
        generate_prompt_catalog(REPO_ROOT, {s.name for s in schemas})
        if "prompts" in catalogs
        else []
    )
    timestamp = datetime.now(UTC).isoformat()
    source_fields = ("catalog", "entry_id", "source_file", "source_line", "source_priority_rank")
    source_map = [
        dict(zip(source_fields, e, strict=True), extraction_timestamp=timestamp)
        for e in sorted(
            [
                ("tools", cf.finding.name, cf.finding.source_file, cf.finding.line_number, 6)
                for cf in tools
            ]
            + [("components", c.component_id, c.source_file, 0, 4) for c in components]
            + [("resources", r.resource_id, r.path, 0, r.source_priority_rank) for r in resources]
            + [("prompts", p.prompt_id, p.path, 0, 8) for p in prompts],
            key=lambda e: e[:2],
        )
    ]
    version = {
        "generation_timestamp": timestamp,
        "git_head": repo_map.git_head,
        "pipeline_version": config.get("version", ""),
        "tool_count": len(schemas),
        "component_count": len(components),
        "resource_count": len(resources),
        "prompt_count": len(prompts),
        "source_map_count": len(source_map),
    }
    report = {
        "summary": {
            "roles_used": role_ids,
            "files_scanned_count": len(files_scanned),
            "tools_extracted_count": len(clean),
            "tools_rejected_count": len(rejected),
            "tools_flagged_count": len(flagged),
            "schemas_emitted_count": len(schemas),
        },
        "phase_summary": dict(Counter(cf.phase_status.value for cf in tools)),
        "scope_summary": dict(Counter(cf.scope.value for cf in tools)),
        "confidence_summary": dict(Counter(cf.confidence.value for cf in tools)),
        "stale_excluded": STALE_GLOBS,
        "files_scanned": sorted(files_scanned),
        "tools_rejected": [
            {"name": cf.finding.name, "source": cf.finding.source_file, "reason": cf.reject_reason}
            for cf in rejected
        ],
        "tools_flagged": [
            {
                "name": cf.finding.name,
                "source": cf.finding.source_file,
                "reason": cf.reject_reason,
                "verdict": cf.policy_verdict.value,
            }
            for cf in flagged
        ],
        "catalog_summary": {
            "tools": len(schemas),
            "components": len(components),
            "resources": len(resources),
            "prompts": len(prompts),
        },
    }
    yaml_outputs = [
        ("component_catalog", "Component catalog: ", [asdict(c) for c in components]),
        ("resource_catalog", "Resource catalog:  ", [asdict(r) for r in resources]),
        ("prompt_catalog", "Prompt catalog:    ", [asdict(p) for p in prompts]),
        ("source_map", "Source map:        ", source_map),
    ]

    if args.json:
        output = {"tools": formatted, "report": report}
        output |= {name: data for name, _, data in yaml_outputs if data}
        json.dump(output | {"version": version}, sys.stdout, indent=2)
        print()
    else:
        out = args.output_dir
        out.mkdir(parents=True, exist_ok=True)
        (out / f"tools_{args.format}.json").write_text(json.dumps(formatted, indent=2))
        (out / "extraction_report.json").write_text(json.dumps(report, indent=2))
        _log(f"Schemas written to: {out / f'tools_{args.format}.json'}")
        _log(f"Report written to:  {out / 'extraction_report.json'}")
        for name, label, data in yaml_outputs:
            if data:
                (out / f"{name}.yaml").write_text(
                    yaml.dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)
                )
                _log(f"{label}{out / f'{name}.yaml'}")
        (out / "version.json").write_text(json.dumps(version, indent=2))
        _log(f"Version:           {out / 'version.json'}")

    _log("")
    _log("=== Extraction Summary ===")
    _log(f"Roles:      {len(role_ids)}")
    _log(f"Files:      {len(files_scanned)}")
    _log(f"Extracted:  {len(clean)} tools")
    _log(f"Flagged:    {len(flagged)} tools (require human review)")
    _log(f"Rejected:   {len(rejected)} findings")
    _log(f"Components: {len(components)}")
    _log(f"Resources:  {len(resources)}")
    _log(f"Prompts:    {len(prompts)}")
    _log(f"Format:     {args.format}")
    if args.verbose and rejected:
        _log("\n--- Rejection reasons ---")
        for reason, count in Counter(cf.reject_reason for cf in rejected).most_common(10):
            _log(f"  [{count:3d}] {reason}")
    if args.verbose and flagged:
        _log("\n--- Flagged for human review ---")
        for cf in flagged:
            _log(f"  {cf.finding.name} ({cf.finding.source_file}) — {cf.reject_reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
