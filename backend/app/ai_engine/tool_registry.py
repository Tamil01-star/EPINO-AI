from dataclasses import dataclass
from pathlib import Path
import shutil
from typing import Any, Awaitable, Callable

from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.core.schemas import ApprovalActionType
from app.security.path_guard import validate_authorized_path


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


async def _handle_file_delete(payload: dict[str, Any]) -> dict[str, Any]:
    target = validate_authorized_path(str(payload.get("target", "")), require_write=True)
    if target.is_dir():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message="Refusing bulk directory delete; select individual authorized files.",
                remediation="Delete specific files or revoke folder access instead.",
                retryable=False,
            ),
            status_code=400,
        )
    target.unlink()
    if target.exists():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message=f"File '{target.name}' still exists after delete attempt.",
                remediation="Check OS file locks and permissions.",
                retryable=False,
            ),
            status_code=500,
        )
    return {"output_location": str(target), "summary": f"Deleted authorized file '{target}'."}


async def _handle_file_move(payload: dict[str, Any]) -> dict[str, Any]:
    src = validate_authorized_path(str(payload.get("source_path", "")), require_write=True)
    raw_dst = Path(str(payload.get("target", "")))
    dst_parent = validate_authorized_path(str(raw_dst.parent), require_write=True)
    dst = dst_parent / raw_dst.name
    shutil.move(str(src), str(dst))
    if not dst.exists():
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.FILE_ACCESS_DENIED,
                user_message=f"Move destination '{dst}' was not created.",
                remediation="Verify destination permissions and disk space.",
                retryable=False,
            ),
            status_code=500,
        )
    return {"output_location": str(dst), "summary": f"Moved '{src.name}' to '{dst}'."}


async def _handle_comm_send(payload: dict[str, Any]) -> dict[str, Any]:
    from app.communication.service import send_approved_message

    return await send_approved_message(
        platform=str(payload.get("platform", "gmail")),
        recipient=str(payload.get("recipient", "")),
        subject=str(payload.get("subject", "EPINO AI Message")),
        body=str(payload.get("body", "")),
    )


tool_registry = ControlledToolRegistry()
tool_registry.register(
    RegisteredTool(
        name="file_delete",
        description="Delete a single authorized writable file after Approval Gate.",
        requires_approval=True,
        approval_action="delete",
        handler=_handle_file_delete,
    )
)
tool_registry.register(
    RegisteredTool(
        name="file_move",
        description="Move/rename an authorized writable file after Approval Gate.",
        requires_approval=True,
        approval_action="move",
        handler=_handle_file_move,
    )
)
tool_registry.register(
    RegisteredTool(
        name="communication_send",
        description="Send an approved message via Gmail, Outlook, Telegram, or WhatsApp Business.",
        requires_approval=True,
        approval_action="send",
        handler=_handle_comm_send,
    )
)
