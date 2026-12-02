"""Pluggable task executors.

Each task_kind maps to a concrete executor class. The registry ``get_executor``
dispatches by kind string.
"""

from __future__ import annotations

from dibaso_common.errors import AppError

from dibaso_workflows.executors.agent_tool import AgentToolExecutor
from dibaso_workflows.executors.ai_step import AIStepExecutor
from dibaso_workflows.executors.base import TaskExecutor
from dibaso_workflows.executors.external_call import ExternalCallExecutor
from dibaso_workflows.executors.human_form import HumanFormExecutor
from dibaso_workflows.executors.robot_call import RobotCallExecutor
from dibaso_workflows.executors.system_step import SystemStepExecutor

_REGISTRY: dict[str, type[TaskExecutor]] = {
    "human_form": HumanFormExecutor,
    "agent_tool": AgentToolExecutor,
    "ai_step": AIStepExecutor,
    "system_step": SystemStepExecutor,
    "robot_call": RobotCallExecutor,
    "external_call": ExternalCallExecutor,
}


def get_executor(task_kind: str) -> TaskExecutor:
    """Return an executor instance for the given task_kind."""
    cls = _REGISTRY.get(task_kind)
    if cls is None:
        raise AppError(
            "WF_UNKNOWN_TASK_KIND", meta={"kind": task_kind, "available": str(sorted(_REGISTRY))}
        )
    return cls()
