from typing import Any

from app.ai_engine.agent import approval_gate
from app.core.errors import EpinoAppException, EpinoError, EpinoErrorCode
from app.database.sqlite import db


async def resolve_approval_decision(
    approval_token: str, approved: bool, edited_payload: str | None = None
) -> dict[str, Any]:
    """Resolves Step 6 Approval Gate decision and executes verified action or cancels cleanly."""
    entry = approval_gate.consume(approval_token)
    if not approved:
        task = db.update_task(
            entry.task_id,
            status="Cancelled",
            tools_used=[entry.tool_name],
            error_detail="Cancelled by user at Approval Gate.",
        )
        return {"task": task, "result_message": "Action cancelled at Approval Gate. Nothing was modified or sent."}

    payload = dict(entry.payload)
    if edited_payload is not None:
        payload["body"] = edited_payload

    try:
        outcome = await entry.executor(payload)
        task = db.update_task(
            entry.task_id,
            status="Completed",
            tools_used=[entry.tool_name],
            output_location=str(outcome.get("output_location") or outcome.get("message_id") or ""),
        )
        return {
            "task": task,
            "result_message": str(outcome.get("summary") or "Approved operation completed and verified."),
            "outcome": outcome,
        }
    except EpinoAppException as exc:
        db.update_task(
            entry.task_id,
            status="Failed",
            tools_used=[entry.tool_name],
            error_detail=f"{exc.error.code.value}: {exc.error.user_message}",
        )
        raise
    except Exception as exc:
        db.update_task(
            entry.task_id,
            status="Failed",
            tools_used=[entry.tool_name],
            error_detail=str(exc),
        )
        raise EpinoAppException(
            EpinoError(
                code=EpinoErrorCode.COMMUNICATION_API_FAILED,
                user_message="Approved action failed during execution.",
                remediation=str(exc),
                retryable=True,
            ),
            status_code=500,
        ) from exc
