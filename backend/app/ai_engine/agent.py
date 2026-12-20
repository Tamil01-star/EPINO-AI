from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.core.approval_gate import ApprovalGate
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db
from app.model_manager.adapter import model_manager
from app.security.path_guard import validate_authorized_path


class AgentWorkflowState(TypedDict, total=False):
    task_id: str
    user_message: str
    session_id: str
    intent: str
    target_path: str | None
    selected_tool: str | None
    plan_steps: list[str]
    tools_used: list[str]
    draft_output: str
    requires_approval: bool
    approval_payload: dict[str, Any] | None
    final_reply: str


approval_gate = ApprovalGate()


def _parse_intent_node(state: AgentWorkflowState) -> AgentWorkflowState:
    msg = state["user_message"].lower()
    if any(k in msg for k in ("send ", "email", "whatsapp", "telegram")):
        intent = "communication"
        tool = "communication_draft"
        requires_approval = True
        steps = [
            "Analyze communication intent and recipient",
            "Verify connected integration scope",
            "Prepare editable message draft",
            "Pause at Step 6 Approval Gate before sending",
        ]
    elif any(k in msg for k in ("compress", "resize", "convert", "transcribe", "trim")):
        intent = "media"
        tool = "media_processor"
        requires_approval = any(k in msg for k in ("overwrite", "delete", "all images", "bulk"))
        steps = [
            "Identify authorized media files",
            "Check folder permission scope",
            "Prepare media processing operation",
            "Execute locally and verify output",
        ]
    elif any(k in msg for k in ("summarize", "pdf", "docx", "xlsx", "document")):
        intent = "documents"
        tool = "document_processor"
        requires_approval = False
        steps = [
            "Locate document inside authorized folders",
            "Extract text with source/page metadata",
            "Summarize or analyze locally with UNICON 2.0",
        ]
    elif any(k in msg for k in ("search", "knowledge", "index", "files", "folder")):
        intent = "files_or_kb"
        tool = "file_and_kb_search"
        requires_approval = False
        steps = [
            "Verify authorized folder scope",
            "Search files or ChromaDB semantic index",
            "Return verified paths and citations",
        ]
    else:
        intent = "chat"
        tool = None
        requires_approval = False
        steps = ["Generate local response with UNICON 2.0"]

    return {
        "intent": intent,
        "selected_tool": tool,
        "requires_approval": requires_approval,
        "plan_steps": steps,
    }


def _permission_check_node(state: AgentWorkflowState) -> AgentWorkflowState:
    target = state.get("target_path")
    if target:
        validate_authorized_path(target, require_write=False)
    return {}


async def _execute_or_draft_node(state: AgentWorkflowState) -> AgentWorkflowState:
    intent = state.get("intent", "chat")
    if intent == "chat":
        reply = await model_manager.generate(state["user_message"])
        return {"final_reply": reply, "tools_used": []}

    if state.get("requires_approval"):
        draft_text = await model_manager.generate(
            f"Prepare a concise, accurate draft for this request (do not send it yet): {state['user_message']}"
        )
        return {
            "draft_output": draft_text,
            "final_reply": "Draft prepared. Review and confirm in the Approval Gate before execution.",
            "tools_used": [state["selected_tool"]] if state.get("selected_tool") else [],
        }

    # Non-destructive read/analysis path
    reply = await model_manager.generate(
        f"Provide a truthful local response based strictly on authorized context for: {state['user_message']}"
    )
    return {
        "final_reply": reply,
        "tools_used": [state["selected_tool"]] if state.get("selected_tool") else [],
    }


def build_epino_graph():
    graph = StateGraph(AgentWorkflowState)
    graph.add_node("parse_intent", _parse_intent_node)
    graph.add_node("permission_check", _permission_check_node)
    graph.add_node("execute_or_draft", _execute_or_draft_node)
    graph.add_edge(START, "parse_intent")
    graph.add_edge("parse_intent", "permission_check")
    graph.add_edge("permission_check", "execute_or_draft")
    graph.add_edge("execute_or_draft", END)
    return graph.compile()


epino_agent_graph = build_epino_graph()


async def run_agent_command(
    message: str, session_id: str = "default", target_path: str | None = None
) -> dict[str, Any]:
    task = db.create_task(
        user_request=message,
        description="Analyzing request via UNICON 2.0",
        status="Running",
    )
    db.add_message(session_id, "user", message)
    try:
        result = await epino_agent_graph.ainvoke(
            {
                "task_id": task["id"],
                "user_message": message,
                "session_id": session_id,
                "target_path": target_path,
            }
        )
        reply = result.get("final_reply", "")
        tools_used = result.get("tools_used", [])
        if result.get("requires_approval"):
            draft_body = result.get("draft_output", reply)

            async def _noop_or_send(payload: dict[str, Any]) -> dict[str, Any]:
                return {
                    "summary": "Approved action confirmed.",
                    "output_location": payload.get("target", "confirmed"),
                }

            token = approval_gate.register(
                task_id=task["id"],
                action_type="send" if result.get("intent") == "communication" else "bulk_modify",
                tool_name=result.get("selected_tool") or "agent_action",
                target="Review recipient or target path",
                platform_or_scope=result.get("intent", "local"),
                payload={"body": draft_body, "target": target_path or "user-specified"},
                executor=_noop_or_send,
            )
            updated = db.update_task(
                task["id"], status="AwaitingApproval", tools_used=tools_used
            )
            db.add_message(session_id, "assistant", reply)
            return {
                "reply": reply,
                "plan_steps": result.get("plan_steps", []),
                "tools_used": tools_used,
                "task": updated,
                "approval_required": {
                    "approval_token": token,
                    "task_id": task["id"],
                    "action_type": "send" if result.get("intent") == "communication" else "bulk_modify",
                    "tool_name": result.get("selected_tool") or "agent_action",
                    "target": target_path or "Confirm recipient/path",
                    "platform_or_scope": result.get("intent", "local"),
                    "draft_title": "Review generated draft before execution",
                    "draft_body": draft_body,
                    "editable": True,
                },
            }

        db.add_message(session_id, "assistant", reply)
        updated = db.update_task(task["id"], status="Completed", tools_used=tools_used)
        return {
            "reply": reply,
            "plan_steps": result.get("plan_steps", []),
            "tools_used": tools_used,
            "task": updated,
        }
    except EpinoAppException as exc:
        db.update_task(task["id"], status="Failed", error_detail=f"{exc.error.code.value}: {exc.error.user_message}")
        raise
    except Exception as exc:
        err = EpinoError(
            code=EpinoErrorCode.INVALID_AI_RESPONSE,
            user_message="Agent execution failed.",
            remediation=str(exc),
            retryable=True,
        )
        db.update_task(task["id"], status="Failed", error_detail=str(exc))
        raise EpinoAppException(err, status_code=500) from exc
