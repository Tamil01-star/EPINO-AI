import re
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.ai_engine.tool_registry import tool_registry
from app.core.approval_gate import ApprovalGate
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db
from app.document_processor.service import extract_document_sections
from app.file_manager.service import list_directory_contents
from app.memory_engine.rag import knowledge_base
from app.model_manager.adapter import model_manager
from app.security.path_guard import validate_authorized_path
from app.security.prompt_guard import wrap_untrusted_context


class AgentWorkflowState(TypedDict, total=False):
    task_id: str
    user_message: str
    session_id: str
    intent: str
    target_path: str | None
    selected_tool: str | None
    approval_action: str | None
    comm_platform: str
    comm_recipient: str
    extracted_paths: list[str]
    plan_steps: list[str]
    tools_used: list[str]
    draft_output: str
    requires_approval: bool
    approval_payload: dict[str, Any] | None
    final_reply: str


approval_gate = ApprovalGate()


def _extract_candidate_paths(message: str) -> list[str]:
    win_paths = re.findall(r'[A-Za-z]:\\[^\s"\'<>|]+', message)
    quoted = re.findall(r'"([^"]+)"', message)
    candidates = win_paths + [q for q in quoted if ("\\" in q or "/" in q)]
    deduped: list[str] = []
    for c in candidates:
        if c not in deduped:
            deduped.append(c)
    return deduped


def _parse_intent_node(state: AgentWorkflowState) -> AgentWorkflowState:
    text = state["user_message"]
    msg = text.lower()
    paths = _extract_candidate_paths(text)

    if any(k in msg for k in ("delete ", "remove file", "unlink ")):
        intent = "file_delete"
        tool = "file_delete"
        requires_approval = True
        steps = [
            "Verify target path inside writable authorized folder",
            "Preview destructive deletion in Step 6 Approval Gate",
            "Delete file and verify removal",
        ]
        return {
            "intent": intent,
            "selected_tool": tool,
            "approval_action": "delete",
            "extracted_paths": paths,
            "requires_approval": requires_approval,
            "plan_steps": steps,
        }

    if any(k in msg for k in ("send ", "email", "whatsapp", "telegram")):
        intent = "communication"
        tool = "communication_send"
        requires_approval = True
        platform = "gmail"
        if "outlook" in msg:
            platform = "outlook"
        elif "telegram" in msg:
            platform = "telegram"
        elif "whatsapp" in msg:
            platform = "whatsapp"
        email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        recipient = email_match.group(0) if email_match else "Specify recipient in draft"
        steps = [
            "Analyze communication intent and recipient",
            "Verify connected integration scope",
            "Prepare editable message draft",
            "Pause at Step 6 Approval Gate before sending",
        ]
        return {
            "intent": intent,
            "selected_tool": tool,
            "approval_action": "send",
            "comm_platform": platform,
            "comm_recipient": recipient,
            "extracted_paths": paths,
            "requires_approval": requires_approval,
            "plan_steps": steps,
        }

    if any(k in msg for k in ("compress", "resize", "convert", "transcribe", "trim")):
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
        "extracted_paths": paths,
        "requires_approval": requires_approval,
        "plan_steps": steps,
    }


def _permission_check_node(state: AgentWorkflowState) -> AgentWorkflowState:
    require_write = state.get("intent") == "file_delete"
    target = state.get("target_path")
    if target:
        validate_authorized_path(target, require_write=require_write)
    for path in state.get("extracted_paths", []):
        validate_authorized_path(path, require_write=require_write)
    return {}


async def _execute_or_draft_node(state: AgentWorkflowState) -> AgentWorkflowState:
    intent = state.get("intent", "chat")
    if intent == "chat":
        reply = await model_manager.generate(state["user_message"])
        return {"final_reply": reply, "tools_used": []}

    if intent == "file_delete":
        paths = state.get("extracted_paths", [])
        if not paths:
            raise EpinoAppException(
                EpinoError(
                    code=EpinoErrorCode.FILE_ACCESS_DENIED,
                    user_message="Specify an authorized writable file path to delete.",
                    remediation="Include the full path inside an authorized Read/Write folder.",
                    retryable=False,
                ),
                status_code=400,
            )
        return {
            "target_path": paths[0],
            "draft_output": f"Delete authorized file: {paths[0]}",
            "final_reply": "Destructive file action paused at Step 6 Approval Gate.",
            "tools_used": ["file_delete"],
        }

    if state.get("requires_approval"):
        draft_text = await model_manager.generate(
            f"Prepare a concise, accurate draft for this request (do not send it yet): {state['user_message']}"
        )
        return {
            "draft_output": draft_text,
            "final_reply": "Draft prepared. Review and confirm in the Approval Gate before execution.",
            "tools_used": [state["selected_tool"]] if state.get("selected_tool") else [],
        }

    if intent == "documents" and state.get("extracted_paths"):
        sections = []
        for p in state["extracted_paths"]:
            sections.extend(extract_document_sections(p))
        context = "\n\n".join(
            wrap_untrusted_context(f"{s['file_path']} ({s['location']})", s["text"][:4000])
            for s in sections[:6]
        )
        reply = await model_manager.generate(
            f"Answer or summarize using ONLY the document excerpts below and cite locations.\nRequest: {state['user_message']}\n\n{context}"
        )
        return {"final_reply": reply, "tools_used": ["document_processor"]}

    if intent == "files_or_kb":
        folder_summaries = []
        for folder in db.list_folders():
            entries = list_directory_contents(folder["path"])
            names = ", ".join(e["name"] for e in entries[:25])
            folder_summaries.append(f"{folder['path']}: {names or '(empty)'}")
        kb_context = ""
        try:
            hits = knowledge_base.search(state["user_message"], top_k=4)
            if hits:
                kb_context = "\n".join(
                    wrap_untrusted_context(f"{h['document_path']} ({h['location']})", h["excerpt"])
                    for h in hits
                )
        except EpinoAppException:
            kb_context = ""
        grounded = "\n".join(folder_summaries) + ("\n\n" + kb_context if kb_context else "")
        reply = await model_manager.generate(
            f"Respond truthfully using only these authorized local file/KB findings:\nRequest: {state['user_message']}\n\n{grounded}"
        )
        return {"final_reply": reply, "tools_used": ["file_and_kb_search"]}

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
            tool_name = result.get("selected_tool") or "communication_send"
            registered = tool_registry.get(tool_name)
            action_type = result.get("approval_action") or (
                "send" if result.get("intent") == "communication" else "bulk_modify"
            )
            resolved_target = (
                result.get("comm_recipient")
                or result.get("target_path")
                or target_path
                or "Confirm recipient/path"
            )
            platform_or_scope = result.get("comm_platform") or result.get("intent", "local")

            async def _fallback_executor(payload: dict[str, Any]) -> dict[str, Any]:
                raise EpinoAppException(
                    EpinoError(
                        code=EpinoErrorCode.FILE_ACCESS_DENIED,
                        user_message=f"No registered tool executor for '{tool_name}'.",
                        remediation="Use an explicit supported tool or module workflow.",
                        retryable=False,
                    ),
                    status_code=400,
                )

            token = approval_gate.register(
                task_id=task["id"],
                action_type=action_type,
                tool_name=tool_name,
                target=resolved_target,
                platform_or_scope=platform_or_scope,
                payload={
                    "platform": platform_or_scope,
                    "recipient": resolved_target,
                    "subject": "EPINO AI Message",
                    "body": draft_body,
                    "target": resolved_target,
                },
                executor=registered.handler if registered else _fallback_executor,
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
                    "action_type": action_type,
                    "tool_name": tool_name,
                    "target": resolved_target,
                    "platform_or_scope": platform_or_scope,
                    "draft_title": "Review generated action before execution",
                    "draft_body": draft_body,
                    "editable": action_type == "send",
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
