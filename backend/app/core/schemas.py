from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field

from app.core.errors import EpinoError

TaskStatus = Literal[
    "Pending", "Running", "AwaitingApproval", "Completed", "Failed", "Cancelled"
]
ApprovalActionType = Literal["send", "delete", "overwrite", "move", "bulk_modify"]


class ApiEnvelope(BaseModel):
    model: str = "unicon-2.0"
    status: Literal["success", "awaiting_approval", "error"]
    data: Any = None
    error: EpinoError | None = None


class ChatRequest(BaseModel):
    model: Literal["unicon-2.0"] = "unicon-2.0"
    message: str = Field(min_length=1, max_length=16000)
    mode: Literal["local"] = "local"
    session_id: str | None = None


class ReasonRequest(BaseModel):
    message: str = Field(min_length=1, max_length=16000)


class PlanRequest(BaseModel):
    message: str = Field(min_length=1, max_length=16000)
    authorized_folders: list[str] = Field(default_factory=list)


class ExecuteRequest(BaseModel):
    approval_token: str = Field(min_length=8)
    approved: bool
    edited_payload: str | None = None


class MemoryRequest(BaseModel):
    action: Literal["list", "add", "clear"]
    session_id: str = "default"
    role: Literal["user", "assistant", "system"] | None = None
    content: str | None = None


class DocumentRequest(BaseModel):
    action: Literal["extract", "summarize", "compare", "qa"]
    file_paths: list[str] = Field(min_length=1)
    question: str | None = None


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    folder_path: str | None = None
    top_k: int = Field(default=5, ge=1, le=20)


class ApprovalRequestPayload(BaseModel):
    approval_token: str
    task_id: str
    action_type: ApprovalActionType
    tool_name: str
    target: str
    platform_or_scope: str
    draft_title: str
    draft_body: str
    affected_paths: list[str] = Field(default_factory=list)
    editable: bool = True


class TaskRecordSchema(BaseModel):
    id: str
    user_request: str
    description: str
    status: TaskStatus
    created_at: datetime
    updated_at: datetime
    tools_used: list[str] = Field(default_factory=list)
    output_location: str | None = None
    error_detail: str | None = None


class FolderAuthRequest(BaseModel):
    path: str = Field(min_length=1)
    read_only: bool = True


class FolderIndexRequest(BaseModel):
    folder_path: str = Field(min_length=1)


class ImageProcessRequest(BaseModel):
    source_path: str = Field(min_length=1)
    output_path: str = Field(min_length=1)
    max_width: int | None = Field(default=None, ge=16, le=16000)
    quality: int = Field(default=80, ge=10, le=100)


class MediaPathRequest(BaseModel):
    source_path: str = Field(min_length=1)


class MediaTtsRequest(BaseModel):
    text: str = Field(min_length=1, max_length=8000)
    output_path: str = Field(min_length=1)


class VideoProcessRequest(BaseModel):
    source_path: str = Field(min_length=1)
    output_path: str = Field(min_length=1)
    operation: Literal["trim", "extract_audio", "convert"]
    start_sec: float | None = Field(default=None, ge=0.0)
    end_sec: float | None = Field(default=None, ge=0.0)


class WorkflowSummarizeEmailRequest(BaseModel):
    file_paths: list[str] = Field(min_length=1)
    recipient: str = Field(min_length=1)
    platform: Literal["gmail", "outlook", "telegram", "whatsapp"] = "gmail"


class WorkflowCompressImagesRequest(BaseModel):
    image_paths: list[str] = Field(min_length=1)
    output_dir: str = Field(min_length=1)
    quality: int = Field(default=80, ge=10, le=100)


class CommDraftRequest(BaseModel):
    platform: Literal["whatsapp", "telegram", "gmail", "outlook"]
    recipient: str = Field(min_length=1)
    subject: str = "EPINO AI Message"
    instruction: str = Field(min_length=1, max_length=8000)


class CommUnreadRequest(BaseModel):
    platform: Literal["whatsapp", "telegram", "gmail", "outlook"]
    limit: int = Field(default=5, ge=1, le=20)


class CloudBackupRequest(BaseModel):
    bucket_name: str | None = None
    endpoint_url: str | None = None


class AuthCredentialsRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=6, max_length=256)
    display_name: str | None = None


class CommCredentialRequest(BaseModel):
    key: Literal[
        "whatsapp_access_token",
        "whatsapp_phone_number_id",
        "telegram_bot_token",
        "gmail_oauth_token",
        "ms_graph_oauth_token",
        "neon_database_url",
        "r2_access_key_id",
        "r2_secret_access_key",
        "r2_endpoint_url",
        "r2_bucket_name",
        "supabase_url",
        "supabase_anon_key",
        "cloud_api_url",
    ]
    value: str = Field(min_length=1)


class SettingsUpdateRequest(BaseModel):
    theme: Literal["dark", "light", "system"] | None = None
    auto_index_authorized_folders: bool | None = None
    privacy_redact_logs: bool | None = None
    cloud_backup_enabled: bool | None = None
