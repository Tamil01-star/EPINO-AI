from dataclasses import dataclass
from typing import Any, Awaitable, Callable

from app.core.schemas import ApprovalActionType


@dataclass(frozen=True)
class RegisteredTool:
    name: str
    description: str
    requires_approval: bool
    approval_action: ApprovalActionType | None
    handler: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]


class ControlledToolRegistry:
    """Permission-controlled registry of allowed tools (no arbitrary shell execution)."""

    def __init__(self) -> None:
        self._tools: dict[str, RegisteredTool] = {}

    def register(self, tool: RegisteredTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> RegisteredTool | None:
        return self._tools.get(name)

    def list_metadata(self) -> list[dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "requires_approval": t.requires_approval,
            }
            for t in self._tools.values()
        ]


tool_registry = ControlledToolRegistry()
