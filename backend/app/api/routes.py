import asyncio
import os
from pathlib import Path
import shutil
from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.ai_engine.agent import run_agent_command
from app.cloud.service import (
    auth_login,
    auth_logout,
    auth_signup,
    backup_metadata_snapshot,
    get_auth_session,
    get_cloud_status,
    sync_history_with_cloud,
)
from app.communication.service import (
    check_unread_messages,
    delete_keychain_credential,
    list_account_statuses,
    prepare_communication_draft,
    store_keychain_credential,
)
from app.core.config import settings
from app.core.schemas import (
    ApiEnvelope,
    AuthCredentialsRequest,
    ChatRequest,
    CloudBackupRequest,
    CommCredentialRequest,
    CommDraftRequest,
    CommUnreadRequest,
    DocumentRequest,
    ExecuteRequest,
    FolderAuthRequest,
    FolderIndexRequest,
    ImageProcessRequest,
    MediaPathRequest,
    MediaTtsRequest,
    MemoryRequest,
    PlanRequest,
    ReasonRequest,
    SearchRequest,
    SettingsUpdateRequest,
    VideoProcessRequest,
    WorkflowCompressImagesRequest,
    WorkflowSummarizeEmailRequest,
)
from app.database.sqlite import db
from app.document_processor.service import process_document_action
from app.execution_engine.runner import resolve_approval_decision
from app.file_manager.service import (
    authorize_local_folder,
    list_directory_contents,
    revoke_local_folder,
)
from app.media_processor.service import (
    compress_or_convert_image,
    extract_image_ocr,
    run_ffmpeg_media_op,
    synthesize_speech_local,
    transcribe_audio_local,
)
from app.memory_engine.rag import knowledge_base
from app.model_manager.adapter import model_manager
from app.workflows.engine import (
    prepare_bulk_image_compress_workflow,
    prepare_summarize_and_email_workflow,
)

router = APIRouter(prefix="/v1")


def _measure_app_data_bytes(root: Path) -> int:
    """Fast scan of EPINO AI runtime data excluding dev toolchains (Rust/Cargo/npm/pip)."""
    if not root.exists():
        return 0
    total = 0
    stack = [root]
    skip_dirs = {"toolchains", "pip", "npm"}
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_dir(follow_symlinks=False):
                            if entry.name not in skip_dirs:
                                stack.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            total += entry.stat(follow_symlinks=False).st_size
                    except OSError:
                        continue
        except OSError:
            continue
    return total


@router.get("/status", response_model=ApiEnvelope)
async def get_status() -> ApiEnvelope:
    model_info = model_manager.get_status()
    cloud_info = await asyncio.to_thread(get_cloud_status)
    total = await asyncio.to_thread(_measure_app_data_bytes, settings.local_data_dir)
    disk_used_gb = round(total / (1024**3), 3)
    free_gb = round(shutil.disk_usage(settings.project_root).free / (1024**3), 2)

    cloud_label = (
        "Configured"
        if cloud_info["configured"]
        else ("Supabase Ready" if cloud_info.get("supabase_configured") else "Optional (Offline OK)")
    )

    return ApiEnvelope(
        status="success",
        data={
            "backend_connected": True,
            "local_ai_ready": bool(model_info["loaded"]),
            "local_ai_label": "UNICON 2.0 Ready" if model_info["loaded"] else "Not Loaded",
            "cloud_optional_configured": cloud_info["configured"],
            "cloud_label": cloud_label,
            "storage_used_gb": disk_used_gb,
            "storage_quota_gb": settings.storage_quota_gb,
            "disk_free_gb": free_gb,
            "internet_connected": False,
            "missing_artifacts": model_info["missing_artifacts"],
        },
    )


@router.get("/models", response_model=ApiEnvelope)
async def get_models() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=model_manager.get_status())


@router.post("/models/load", response_model=ApiEnvelope)
async def load_model() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=await model_manager.load())


@router.post("/models/unload", response_model=ApiEnvelope)
async def unload_model() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=await model_manager.unload())


@router.post("/chat", response_model=ApiEnvelope)
async def chat(req: ChatRequest) -> ApiEnvelope:
    res = await run_agent_command(req.message, session_id=req.session_id or "default")
    return ApiEnvelope(status="success", data=res)


@router.post("/reason", response_model=ApiEnvelope)
async def reason(req: ReasonRequest) -> ApiEnvelope:
    reply = await model_manager.generate(
        f"Extract structured intent (task, source, target) for: {req.message}"
    )
    return ApiEnvelope(status="success", data={"reasoning": reply})


@router.post("/plan", response_model=ApiEnvelope)
async def plan(req: PlanRequest) -> ApiEnvelope:
    reply = await model_manager.generate(
        f"Create a step-by-step tool execution plan within authorized folders {req.authorized_folders} for: {req.message}"
    )
    return ApiEnvelope(status="success", data={"plan": reply})


@router.post("/execute", response_model=ApiEnvelope)
async def execute(req: ExecuteRequest) -> ApiEnvelope:
    res = await resolve_approval_decision(
        req.approval_token, req.approved, req.edited_payload
    )
    return ApiEnvelope(status="success", data=res)


@router.post("/memory", response_model=ApiEnvelope)
async def memory(req: MemoryRequest) -> ApiEnvelope:
    if req.action == "clear":
        db.clear_messages(req.session_id)
        return ApiEnvelope(status="success", data={"cleared": True})
    if req.action == "add" and req.content:
        msg = db.add_message(req.session_id, req.role or "user", req.content)
        return ApiEnvelope(status="success", data=msg)
    return ApiEnvelope(status="success", data=db.list_messages(req.session_id))


@router.post("/documents", response_model=ApiEnvelope)
async def documents(req: DocumentRequest) -> ApiEnvelope:
    res = await process_document_action(req.action, req.file_paths, req.question)
    return ApiEnvelope(status="success", data=res)


@router.post("/search", response_model=ApiEnvelope)
async def search(req: SearchRequest) -> ApiEnvelope:
    hits = knowledge_base.search(req.query, folder_path=req.folder_path, top_k=req.top_k)
    return ApiEnvelope(status="success", data=hits)


@router.post("/kb/index", response_model=ApiEnvelope)
async def index_kb_folder(req: FolderIndexRequest) -> ApiEnvelope:
    res = knowledge_base.index_folder(req.folder_path)
    return ApiEnvelope(status="success", data=res)


@router.delete("/kb/index", response_model=ApiEnvelope)
async def delete_kb_index(folder_path: str = Query(..., min_length=1)) -> ApiEnvelope:
    knowledge_base.remove_folder_index(folder_path)
    return ApiEnvelope(status="success", data={"removed": folder_path})


@router.get("/tasks", response_model=ApiEnvelope)
async def get_tasks() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=db.list_tasks())


@router.get("/folders", response_model=ApiEnvelope)
async def get_folders() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=db.list_folders())


@router.post("/folders/authorize", response_model=ApiEnvelope)
async def authorize_folder(req: FolderAuthRequest) -> ApiEnvelope:
    record = authorize_local_folder(req.path, read_only=req.read_only)
    return ApiEnvelope(status="success", data=record)


@router.delete("/folders", response_model=ApiEnvelope)
async def revoke_folder(path: str = Query(..., min_length=1)) -> ApiEnvelope:
    revoked = revoke_local_folder(path)
    return ApiEnvelope(status="success", data={"revoked": revoked, "path": path})


@router.get("/folders/browse", response_model=ApiEnvelope)
async def browse_folder(path: str = Query(..., min_length=1), query: str = "") -> ApiEnvelope:
    return ApiEnvelope(status="success", data=list_directory_contents(path, query=query))


@router.post("/media/image", response_model=ApiEnvelope)
async def process_image(req: ImageProcessRequest) -> ApiEnvelope:
    res = compress_or_convert_image(
        req.source_path, req.output_path, max_width=req.max_width, quality=req.quality
    )
    return ApiEnvelope(status="success", data=res)


@router.post("/media/ocr", response_model=ApiEnvelope)
async def ocr_image(req: MediaPathRequest) -> ApiEnvelope:
    return ApiEnvelope(status="success", data=extract_image_ocr(req.source_path))


@router.post("/media/transcribe", response_model=ApiEnvelope)
async def transcribe_audio(req: MediaPathRequest) -> ApiEnvelope:
    return ApiEnvelope(status="success", data=transcribe_audio_local(req.source_path))


@router.post("/media/tts", response_model=ApiEnvelope)
async def tts_audio(req: MediaTtsRequest) -> ApiEnvelope:
    return ApiEnvelope(status="success", data=synthesize_speech_local(req.text, req.output_path))


@router.post("/media/video", response_model=ApiEnvelope)
async def process_video(req: VideoProcessRequest) -> ApiEnvelope:
    res = run_ffmpeg_media_op(
        req.source_path,
        req.output_path,
        operation=req.operation,
        start_sec=req.start_sec,
        end_sec=req.end_sec,
    )
    return ApiEnvelope(status="success", data=res)


@router.post("/workflows/summarize-email", response_model=ApiEnvelope)
async def workflow_summarize_email(req: WorkflowSummarizeEmailRequest) -> ApiEnvelope:
    res = await prepare_summarize_and_email_workflow(
        req.file_paths, req.recipient, platform=req.platform
    )
    return ApiEnvelope(status="awaiting_approval", data=res)


@router.post("/workflows/compress-images", response_model=ApiEnvelope)
async def workflow_compress_images(req: WorkflowCompressImagesRequest) -> ApiEnvelope:
    res = await prepare_bulk_image_compress_workflow(
        req.image_paths, req.output_dir, quality=req.quality
    )
    return ApiEnvelope(status="awaiting_approval", data=res)


@router.get("/communication/accounts", response_model=ApiEnvelope)
async def get_comm_accounts() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=list_account_statuses())


@router.post("/communication/draft", response_model=ApiEnvelope)
async def draft_communication(req: CommDraftRequest) -> ApiEnvelope:
    res = await prepare_communication_draft(
        req.platform, req.recipient, req.subject, req.instruction
    )
    return ApiEnvelope(status="awaiting_approval", data=res)


@router.post("/communication/unread", response_model=ApiEnvelope)
async def unread_communication(req: CommUnreadRequest) -> ApiEnvelope:
    res = await check_unread_messages(req.platform, limit=req.limit)
    return ApiEnvelope(status="success", data=res)


@router.post("/communication/credentials", response_model=ApiEnvelope)
async def save_comm_credential(req: CommCredentialRequest) -> ApiEnvelope:
    store_keychain_credential(req.key, req.value)
    return ApiEnvelope(status="success", data={"stored": req.key})


@router.delete("/communication/credentials", response_model=ApiEnvelope)
async def remove_comm_credential(key: str = Query(..., min_length=1)) -> ApiEnvelope:
    delete_keychain_credential(key)
    return ApiEnvelope(status="success", data={"deleted": key})


@router.get("/cloud/status", response_model=ApiEnvelope)
async def cloud_status() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=get_cloud_status())


@router.post("/cloud/backup", response_model=ApiEnvelope)
async def cloud_backup(req: CloudBackupRequest) -> ApiEnvelope:
    return ApiEnvelope(
        status="success",
        data=backup_metadata_snapshot(
            bucket_name=req.bucket_name, endpoint_url=req.endpoint_url
        ),
    )


@router.get("/auth/me", response_model=ApiEnvelope)
async def get_auth_me() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=get_auth_session())


@router.post("/auth/signup", response_model=ApiEnvelope)
async def post_auth_signup(req: AuthCredentialsRequest) -> ApiEnvelope:
    return ApiEnvelope(
        status="success",
        data=await auth_signup(req.email, req.password, req.display_name),
    )


@router.post("/auth/login", response_model=ApiEnvelope)
async def post_auth_login(req: AuthCredentialsRequest) -> ApiEnvelope:
    return ApiEnvelope(
        status="success",
        data=await auth_login(req.email, req.password),
    )


@router.post("/auth/logout", response_model=ApiEnvelope)
async def post_auth_logout() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=await auth_logout())


@router.post("/history/sync", response_model=ApiEnvelope)
async def post_history_sync() -> ApiEnvelope:
    return ApiEnvelope(status="success", data=await sync_history_with_cloud())


@router.get("/settings", response_model=ApiEnvelope)
async def get_app_settings() -> ApiEnvelope:
    raw = db.get_settings()
    return ApiEnvelope(
        status="success",
        data={
            "theme": raw.get("theme", "dark"),
            "model_dir": str(settings.models_dir),
            "local_data_dir": str(settings.local_data_dir),
            "auto_index_authorized_folders": raw.get("auto_index_authorized_folders") == "true",
            "privacy_redact_logs": raw.get("privacy_redact_logs", "true") == "true",
            "cloud_backup_enabled": raw.get("cloud_backup_enabled") == "true",
        },
    )


@router.put("/settings", response_model=ApiEnvelope)
async def update_app_settings(req: SettingsUpdateRequest) -> ApiEnvelope:
    updates: dict[str, str] = {}
    if req.theme is not None:
        updates["theme"] = req.theme
    if req.auto_index_authorized_folders is not None:
        updates["auto_index_authorized_folders"] = (
            "true" if req.auto_index_authorized_folders else "false"
        )
    if req.privacy_redact_logs is not None:
        updates["privacy_redact_logs"] = "true" if req.privacy_redact_logs else "false"
    if req.cloud_backup_enabled is not None:
        updates["cloud_backup_enabled"] = "true" if req.cloud_backup_enabled else "false"
    if updates:
        db.update_settings(updates)
    return await get_app_settings()


@router.websocket("/ws/events")
async def ws_events(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            _ = await websocket.receive_text()
            await websocket.send_json({"status": "connected", "tasks": db.list_tasks(limit=10)})
    except WebSocketDisconnect:
        return
