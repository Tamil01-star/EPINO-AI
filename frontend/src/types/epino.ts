export type ModuleId =
  | 'home'
  | 'ai-assistant'
  | 'my-files'
  | 'documents'
  | 'media-studio'
  | 'communication'
  | 'ai-workflows'
  | 'knowledge-base'
  | 'task-history'
  | 'model-manager'
  | 'cloud-storage'
  | 'settings';

export type ThemeMode = 'dark' | 'light' | 'system';

export type TaskStatus =
  | 'Pending'
  | 'Running'
  | 'AwaitingApproval'
  | 'Completed'
  | 'Failed'
  | 'Cancelled';

export type EpinoErrorCode =
  | 'MODEL_UNAVAILABLE'
  | 'MODEL_LOAD_FAILED'
  | 'API_CONNECTION_FAILED'
  | 'INVALID_AI_RESPONSE'
  | 'UNSUPPORTED_FILE_FORMAT'
  | 'FILE_ACCESS_DENIED'
  | 'FOLDER_PERMISSION_REVOKED'
  | 'DATABASE_CONNECTION_FAILED'
  | 'EMBEDDING_GENERATION_FAILED'
  | 'MEDIA_PROCESSING_FAILED'
  | 'COMMUNICATION_API_FAILED'
  | 'NETWORK_UNAVAILABLE'
  | 'TASK_CANCELLED'
  | 'INSUFFICIENT_STORAGE';

export interface EpinoError {
  code: EpinoErrorCode;
  user_message: string;
  remediation: string;
  retryable: boolean;
}

export interface ModuleNavItem {
  id: ModuleId;
  label: string;
  icon: string;
  description: string;
}

export interface SystemStatusSnapshot {
  backend_connected: boolean;
  local_ai_ready: boolean;
  local_ai_label: string;
  cloud_optional_configured: boolean;
  cloud_label: string;
  storage_used_gb: number | null;
  storage_quota_gb: number | null;
  internet_connected: boolean;
  missing_artifacts: string[];
}

export interface ModelStatusResponse {
  model: 'unicon-2.0';
  status: 'ready' | 'loading' | 'unavailable' | 'error';
  available_offline: boolean;
  loaded: boolean;
  runtime: string | null;
  model_path: string;
  missing_artifacts: string[];
  memory_mb: number | null;
  disk_gb: number | null;
  error: EpinoError | null;
}

export interface TaskRecord {
  id: string;
  user_request: string;
  description: string;
  status: TaskStatus;
  created_at: string;
  updated_at: string;
  tools_used: string[];
  output_location: string | null;
  error_detail: string | null;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  plan_steps?: string[];
  tools_used?: string[];
  error?: EpinoError;
}

export type ApprovalActionType =
  | 'send'
  | 'delete'
  | 'overwrite'
  | 'move'
  | 'bulk_modify';

export interface ApprovalRequest {
  approval_token: string;
  task_id: string;
  action_type: ApprovalActionType;
  tool_name: string;
  target: string;
  platform_or_scope: string;
  draft_title: string;
  draft_body: string;
  affected_paths?: string[];
  editable: boolean;
}

export interface AuthorizedFolder {
  id: string;
  path: string;
  label: string;
  read_only: boolean;
  indexed: boolean;
  file_count: number | null;
  granted_at: string;
}

export interface FileEntry {
  name: string;
  path: string;
  is_dir: boolean;
  file_type: string;
  size_bytes: number;
  modified_at: string;
}

export interface DocumentCitation {
  file_path: string;
  page_or_location: string;
  snippet: string;
}

export interface SearchHit {
  document_path: string;
  location: string;
  score: number;
  excerpt: string;
}

export type CommPlatform = 'whatsapp' | 'telegram' | 'gmail' | 'outlook';

export interface CommunicationAccount {
  platform: CommPlatform;
  label: string;
  connected: boolean;
  account_hint: string | null;
  notes: string;
}

export interface AppSettings {
  theme: ThemeMode;
  model_dir: string;
  local_data_dir: string;
  auto_index_authorized_folders: boolean;
  privacy_redact_logs: boolean;
  cloud_backup_enabled: boolean;
}

export interface AuthSession {
  authenticated: boolean;
  email: string | null;
  cloud_configured?: boolean;
  access_token?: string | null;
  confirmation_required?: boolean;
}
