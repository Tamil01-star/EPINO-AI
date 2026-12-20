from typing import Any

from app.ai_engine.agent import approval_gate
from app.database.sqlite import db
from app.document_processor.service import process_document_action
from app.media_processor.service import compress_or_convert_image


async def prepare_summarize_and_email_workflow(
    file_paths: list[str], recipient: str, platform: str = "gmail"
) -> dict[str, Any]:
    """Prepares a multi-step document summary + outbound draft paused at Approval Gate."""
    task = db.create_task(
        user_request=f"Summarize {len(file_paths)} doc(s) and draft {platform} message to {recipient}",
        description="Multi-step summarize & communication workflow",
        status="Running",
        tools_used=["document_processor", f"{platform}_draft"],
    )
    summary_res = await process_document_action("summarize", file_paths)
    draft_body = str(summary_res.get("answer", ""))

    async def _send_stub(payload: dict[str, Any]) -> dict[str, Any]:
        from app.communication.service import send_approved_message

        return await send_approved_message(
            platform=payload["platform"],
            recipient=payload["recipient"],
            subject=payload.get("subject", "EPINO AI Summary"),
            body=payload["body"],
        )

    token = approval_gate.register(
        task_id=task["id"],
        action_type="send",
        tool_name=f"{platform}_send",
        target=recipient,
        platform_or_scope=platform,
        payload={"platform": platform, "recipient": recipient, "subject": "Document Summary", "body": draft_body},
        executor=_send_stub,
    )
    db.update_task(task["id"], status="AwaitingApproval")
    return {
        "task_id": task["id"],
        "approval_required": {
            "approval_token": token,
            "task_id": task["id"],
            "action_type": "send",
            "tool_name": f"{platform}_send",
            "target": recipient,
            "platform_or_scope": platform,
            "draft_title": f"Draft {platform} message",
            "draft_body": draft_body,
            "affected_paths": file_paths,
            "editable": True,
        },
    }


async def prepare_bulk_image_compress_workflow(
    image_paths: list[str], output_dir: str, quality: int = 80
) -> dict[str, Any]:
    """Prepares batch image compression paused at Approval Gate before modifying files."""
    task = db.create_task(
        user_request=f"Compress {len(image_paths)} image(s)",
        description="Batch local image compression workflow",
        status="AwaitingApproval",
        tools_used=["media_processor"],
    )

    async def _compress_batch(payload: dict[str, Any]) -> dict[str, Any]:
        from pathlib import Path

        outputs = []
        for img_path in payload["paths"]:
            src = Path(img_path)
            dst = str(Path(payload["output_dir"]) / f"{src.stem}_compressed{src.suffix}")
            outputs.append(compress_or_convert_image(img_path, dst, quality=payload["quality"]))
        return {"output_location": payload["output_dir"], "summary": f"Compressed {len(outputs)} image(s)."}

    token = approval_gate.register(
        task_id=task["id"],
        action_type="bulk_modify",
        tool_name="media_processor.batch_compress",
        target=output_dir,
        platform_or_scope="authorized_local_folder",
        payload={"paths": image_paths, "output_dir": output_dir, "quality": quality},
        executor=_compress_batch,
    )
    return {
        "task_id": task["id"],
        "approval_required": {
            "approval_token": token,
            "task_id": task["id"],
            "action_type": "bulk_modify",
            "tool_name": "media_processor.batch_compress",
            "target": output_dir,
            "platform_or_scope": "authorized_local_folder",
            "draft_title": f"Compress {len(image_paths)} image(s) into {output_dir}",
            "draft_body": "\n".join(image_paths),
            "affected_paths": image_paths,
            "editable": False,
        },
    }
