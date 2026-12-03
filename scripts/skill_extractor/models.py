"""Data models for the skill extraction pipeline.

Uses dataclasses (stdlib) to avoid adding pydantic as a dependency for scripts/.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ImplementationStatus(str, enum.Enum):
    IMPLEMENTED = "implemented"
    PARTIALLY_IMPLEMENTED = "partially_implemented"
    PLANNED = "planned"
    MISSING = "missing"
    DEPRECATED = "deprecated"


class PhaseStatus(str, enum.Enum):
    IMPLEMENTED = "phase_implemented"
    ACTIVE = "phase_active"
    PLANNED = "phase_planned"
    FUTURE = "phase_future"


class ScopeClassification(str, enum.Enum):
    PUBLIC_FRAMEWORK = "public_framework"
    PUBLIC_EXAMPLE = "public_example"
    PUBLIC_CONTRACT = "public_contract"
    PUBLIC_MOCK = "public_mock"
    EXTERNAL_PROPRIETARY = "external_proprietary"
    PLANNED_ONLY = "planned_only"


class Confidence(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class PolicyVerdict(str, enum.Enum):
    ALLOW = "allow"
    REJECT = "reject"
    FLAG_HUMAN_REVIEW = "flag_human_review"


class FindingKind(str, enum.Enum):
    FASTAPI_ROUTE = "fastapi_route"
    MCP_TOOL = "mcp_tool"
    PYDANTIC_MODEL = "pydantic_model"
    RUST_PYFUNCTION = "rust_pyfunction"
    RUST_PYMETHODS = "rust_pymethods"
    EXPORTED_FUNCTION = "exported_function"
    CCF_API = "ccf_api"
    CLI_SCRIPT = "cli_script"


# ---------------------------------------------------------------------------
# Core data models
# ---------------------------------------------------------------------------


@dataclass
class Parameter:
    name: str
    annotation: str
    default: str | None = None
    description: str = ""


@dataclass
class RawFinding:
    """A single extracted capability before policy or classification."""

    kind: FindingKind
    name: str
    source_file: str
    line_number: int
    parameters: list[Parameter] = field(default_factory=list)
    return_annotation: str = ""
    decorators: list[str] = field(default_factory=list)
    docstring: str = ""
    # For Pydantic models, fields instead of parameters
    model_fields: list[Parameter] = field(default_factory=list)
    # HTTP method + path for routes
    http_method: str = ""
    http_path: str = ""
    # Role that found it
    role_id: str = ""


@dataclass
class PolicyResult:
    """Finding after extraction policy evaluation."""

    finding: RawFinding
    verdict: PolicyVerdict
    reject_reason: str = ""


@dataclass
class ClassifiedFinding:
    """Finding after full classification pipeline."""

    finding: RawFinding
    implementation_status: ImplementationStatus = ImplementationStatus.IMPLEMENTED
    phase_status: PhaseStatus = PhaseStatus.IMPLEMENTED
    scope: ScopeClassification = ScopeClassification.PUBLIC_FRAMEWORK
    confidence: Confidence = Confidence.HIGH
    policy_verdict: PolicyVerdict = PolicyVerdict.ALLOW
    reject_reason: str = ""


@dataclass
class ToolSchema:
    """Final emitted tool schema."""

    name: str
    description: str
    parameters: dict[str, Any] = field(default_factory=dict)
    required: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Preflight / Repo map
# ---------------------------------------------------------------------------


@dataclass
class ComponentInfo:
    """A discovered repo component."""

    name: str
    path: str
    kind: str  # app, lib, package, crate, example, infra
    has_readme: bool = False
    has_agent_checklist: bool = False
    has_source: bool = False
    source_files: list[str] = field(default_factory=list)


@dataclass
class RepoMap:
    """Preflight output: the active repo state."""

    git_head: str
    components: list[ComponentInfo] = field(default_factory=list)
    phase_status: dict[str, str] = field(default_factory=dict)
    stale_exclusions: list[str] = field(default_factory=list)
    source_docs_loaded: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Extraction report
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Catalog data models
# ---------------------------------------------------------------------------


@dataclass
class ComponentCatalogEntry:
    """A component in the component catalog."""

    component_id: str
    component_type: str  # app | lib | package | crate | example | infra
    path: str
    purpose: str
    implementation_scope: str  # ScopeClassification value
    implementation_status: str  # ImplementationStatus value
    phase: str
    has_readme: bool = False
    has_agent_checklist: bool = False
    stable_surfaces: list[str] = field(default_factory=list)
    validation_command: str = ""
    source_file: str = ""


@dataclass
class ResourceCatalogEntry:
    """A resource in the resource catalog."""

    resource_id: str
    resource_type: str  # doc | contract | index | manifest | checklist | schema
    path: str
    purpose: str
    source_priority_rank: int
    audience: str = "both"  # agents | humans | both


@dataclass
class PromptCatalogEntry:
    """A prompt in the prompt catalog."""

    prompt_id: str
    path: str
    purpose: str
    depends_on_tools: list[str] = field(default_factory=list)
    workflow_scope: str = ""


@dataclass
class SourceMapEntry:
    """A source provenance entry."""

    catalog: str  # "tools" | "components" | "resources" | "prompts"
    entry_id: str
    source_file: str
    source_line: int = 0
    source_priority_rank: int = 0
    extraction_timestamp: str = ""


# ---------------------------------------------------------------------------
# Extraction report
# ---------------------------------------------------------------------------


@dataclass
class ExtractionReport:
    """Final report for an extraction run."""

    roles_used: list[str] = field(default_factory=list)
    files_scanned: list[str] = field(default_factory=list)
    tools_extracted: list[ClassifiedFinding] = field(default_factory=list)
    tools_rejected: list[PolicyResult] = field(default_factory=list)
    tools_flagged: list[ClassifiedFinding] = field(default_factory=list)
    schemas_emitted: list[ToolSchema] = field(default_factory=list)
    phase_summary: dict[str, int] = field(default_factory=dict)
    scope_summary: dict[str, int] = field(default_factory=dict)
    confidence_summary: dict[str, int] = field(default_factory=dict)
    stale_excluded: list[str] = field(default_factory=list)
