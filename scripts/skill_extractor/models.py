"""Dataclasses and enums shared by the skill extraction pipeline (stdlib only)."""

import enum
from dataclasses import dataclass, field


class ImplementationStatus(enum.StrEnum):
    IMPLEMENTED = "implemented"
    PLANNED = "planned"
    MISSING = "missing"


class PhaseStatus(enum.StrEnum):
    IMPLEMENTED = "phase_implemented"
    FUTURE = "phase_future"


class ScopeClassification(enum.StrEnum):
    PUBLIC_FRAMEWORK = "public_framework"
    PUBLIC_EXAMPLE = "public_example"
    PUBLIC_CONTRACT = "public_contract"
    PUBLIC_MOCK = "public_mock"


class Confidence(enum.StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class PolicyVerdict(enum.StrEnum):
    ALLOW = "allow"
    REJECT = "reject"
    FLAG_HUMAN_REVIEW = "flag_human_review"


class FindingKind(enum.StrEnum):
    FASTAPI_ROUTE = "fastapi_route"
    MCP_TOOL = "mcp_tool"
    PYDANTIC_MODEL = "pydantic_model"
    RUST_PYFUNCTION = "rust_pyfunction"
    RUST_PYMETHODS = "rust_pymethods"
    EXPORTED_FUNCTION = "exported_function"
    CLI_SCRIPT = "cli_script"


@dataclass
class Parameter:
    name: str
    annotation: str
    default: str | None = None
    description: str = ""


@dataclass
class RawFinding:
    """Parameters hold a model's fields for PYDANTIC_MODEL findings."""

    kind: FindingKind
    name: str
    source_file: str
    line_number: int
    parameters: list[Parameter] = field(default_factory=list)
    docstring: str = ""
    http_method: str = ""
    http_path: str = ""
    role_id: str = ""


@dataclass
class ClassifiedFinding:
    finding: RawFinding
    policy_verdict: PolicyVerdict
    reject_reason: str
    phase_status: PhaseStatus
    scope: ScopeClassification
    confidence: Confidence


@dataclass
class ToolSchema:
    name: str
    description: str
    parameters: dict
    required: list[str]
    metadata: dict[str, str]


@dataclass
class ComponentInfo:
    name: str
    path: str
    kind: str
    has_readme: bool = False
    has_agent_checklist: bool = False
    has_source: bool = False


@dataclass
class RepoMap:
    git_head: str
    components: list[ComponentInfo] = field(default_factory=list)


@dataclass
class ComponentCatalogEntry:
    component_id: str
    component_type: str
    path: str
    purpose: str
    implementation_scope: str
    implementation_status: str
    phase: str
    has_readme: bool = False
    has_agent_checklist: bool = False
    stable_surfaces: list[str] = field(default_factory=list)
    validation_command: str = ""
    source_file: str = ""


@dataclass
class ResourceCatalogEntry:
    resource_id: str
    resource_type: str
    path: str
    purpose: str
    source_priority_rank: int
    audience: str = "both"


@dataclass
class PromptCatalogEntry:
    prompt_id: str
    path: str
    purpose: str
    depends_on_tools: list[str] = field(default_factory=list)
    workflow_scope: str = ""
