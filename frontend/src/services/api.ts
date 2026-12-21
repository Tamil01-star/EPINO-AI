import type {
  AppSettings,
  ApprovalRequest,
  AuthSession,
  AuthorizedFolder,
  ChatMessage,
  CommunicationAccount,
  DocumentCitation,
  EpinoError,
  FileEntry,
  ModelStatusResponse,
  SearchHit,
  SystemStatusSnapshot,
  TaskRecord,
} from '../types/epino';

import type { CommPlatform } from '../types/epino';

let webAuthToken: string | null = null;

export function setWebAuthToken(token: string | null): void {
  webAuthToken = token;
}

function getApiBase(): string {
  const configured = import.meta.env.VITE_EPINO_API_URL;
  if (configured) return configured;
  return isTauriRuntime() ? 'http://127.0.0.1:8742' : '';
}

export type ApiResult<T> =
  | { ok: true; data: T }
  | { ok: false; error: EpinoError };

function makeConnectionError(detail?: string): EpinoError {
  return {
    code: 'API_CONNECTION_FAILED',
    user_message: 'EPINO AI backend service is not running or unreachable.',
    remediation: detail
      ? `Start the local FastAPI backend on 127.0.0.1:8742 (${detail}).`
      : 'Start the local FastAPI backend on 127.0.0.1:8742.',
    retryable: true,
  };
}

async function requestJson<T>(
  path: string,
  init?: RequestInit,
): Promise<ApiResult<T>> {
  try {
    const response = await fetch(`${getApiBase()}${path}`, {
      ...init,
      headers: {
        'Content-Type': 'application/json',
        ...(webAuthToken ? { Authorization: `Bearer ${webAuthToken}` } : {}),
        ...(init?.headers ?? {}),
      },
    });
    const text = await response.text();
    const parsed = text ? (JSON.parse(text) as Record<string, unknown>) : {};
    if (!response.ok) {
      const err = parsed['error'] as EpinoError | undefined;
      return {
        ok: false,
        error: err ?? makeConnectionError(`HTTP ${response.status}`),
      };
    }
    const payload = (parsed['data'] ?? parsed) as T;
    return { ok: true, data: payload };
  } catch (err) {
    return {
      ok: false,
      error: makeConnectionError(
        err instanceof Error ? err.message : 'Network error',
      ),
    };
  }
}

export function isTauriRuntime(): boolean {
  return typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window;
}

export async function getSystemStatus(): Promise<ApiResult<SystemStatusSnapshot>> {
  return requestJson<SystemStatusSnapshot>('/v1/status');
}

export async function getModelStatus(): Promise<ApiResult<ModelStatusResponse>> {
  return requestJson<ModelStatusResponse>('/v1/models');
}

export async function loadUniconModel(): Promise<ApiResult<ModelStatusResponse>> {
  return requestJson<ModelStatusResponse>('/v1/models/load', { method: 'POST' });
}

export async function unloadUniconModel(): Promise<ApiResult<ModelStatusResponse>> {
  return requestJson<ModelStatusResponse>('/v1/models/unload', { method: 'POST' });
}

export async function sendChatPrompt(
  message: string,
  sessionId?: string,
): Promise<
  ApiResult<{
    reply: string;
    plan_steps?: string[];
    tools_used?: string[];
    approval_required?: ApprovalRequest;
    task?: TaskRecord;
  }>
> {
  return requestJson('/v1/chat', {
    method: 'POST',
    body: JSON.stringify({
      model: 'unicon-2.0',
      message,
      mode: 'local',
      session_id: sessionId,
    }),
  });
}

export async function submitApprovalDecision(
  approvalToken: string,
  approved: boolean,
  editedBody?: string,
): Promise<ApiResult<{ task: TaskRecord; result_message: string }>> {
  return requestJson('/v1/execute', {
    method: 'POST',
    body: JSON.stringify({
      approval_token: approvalToken,
      approved,
      edited_payload: editedBody,
    }),
  });
}

export async function listTasks(): Promise<ApiResult<TaskRecord[]>> {
  return requestJson<TaskRecord[]>('/v1/tasks');
}

export async function listAuthorizedFolders(): Promise<
  ApiResult<AuthorizedFolder[]>
> {
  return requestJson<AuthorizedFolder[]>('/v1/folders');
}

export async function authorizeFolderApi(
  path: string,
  readOnly = true,
): Promise<ApiResult<AuthorizedFolder>> {
  return requestJson<AuthorizedFolder>('/v1/folders/authorize', {
    method: 'POST',
    body: JSON.stringify({ path, read_only: readOnly }),
  });
}

export async function revokeFolderApi(
  path: string,
): Promise<ApiResult<{ revoked: boolean; path: string }>> {
  return requestJson(`/v1/folders?path=${encodeURIComponent(path)}`, {
    method: 'DELETE',
  });
}

export async function browseFolder(
  folderPath: string,
): Promise<ApiResult<FileEntry[]>> {
  return requestJson<FileEntry[]>(
    `/v1/folders/browse?path=${encodeURIComponent(folderPath)}`,
  );
}

export async function processDocumentsApi(
  action: 'extract' | 'summarize' | 'compare' | 'qa',
  filePaths: string[],
  question?: string,
): Promise<
  ApiResult<{
    answer?: string;
    citations?: DocumentCitation[];
    sections?: Array<{ file_path: string; location: string; text: string }>;
  }>
> {
  return requestJson('/v1/documents', {
    method: 'POST',
    body: JSON.stringify({ action, file_paths: filePaths, question }),
  });
}

export async function indexKbFolderApi(
  folderPath: string,
): Promise<
  ApiResult<{ folder_path: string; indexed_files: number; new_chunks: number }>
> {
  return requestJson('/v1/kb/index', {
    method: 'POST',
    body: JSON.stringify({ folder_path: folderPath }),
  });
}

export async function removeKbIndexApi(
  folderPath: string,
): Promise<ApiResult<{ removed: string }>> {
  return requestJson(
    `/v1/kb/index?folder_path=${encodeURIComponent(folderPath)}`,
    { method: 'DELETE' },
  );
}

export async function searchKnowledgeBase(
  query: string,
): Promise<ApiResult<SearchHit[]>> {
  return requestJson<SearchHit[]>('/v1/search', {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
}

export async function processImageApi(payload: {
  source_path: string;
  output_path: string;
  max_width?: number;
  quality?: number;
}): Promise<
  ApiResult<{
    source_path: string;
    output_path: string;
    source_bytes: number;
    output_bytes: number;
  }>
> {
  return requestJson('/v1/media/image', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function ocrImageApi(
  sourcePath: string,
): Promise<ApiResult<{ source_path: string; text: string }>> {
  return requestJson('/v1/media/ocr', {
    method: 'POST',
    body: JSON.stringify({ source_path: sourcePath }),
  });
}

export async function transcribeAudioApi(
  sourcePath: string,
): Promise<
  ApiResult<{
    source_path: string;
    language: string;
    duration_sec: number;
    transcript: string;
  }>
> {
  return requestJson('/v1/media/transcribe', {
    method: 'POST',
    body: JSON.stringify({ source_path: sourcePath }),
  });
}

export async function synthesizeTtsApi(
  text: string,
  outputPath: string,
): Promise<ApiResult<{ output_path: string; output_bytes: number }>> {
  return requestJson('/v1/media/tts', {
    method: 'POST',
    body: JSON.stringify({ text, output_path: outputPath }),
  });
}

export async function processVideoApi(payload: {
  source_path: string;
  output_path: string;
  operation: 'trim' | 'extract_audio' | 'convert';
  start_sec?: number;
  end_sec?: number;
}): Promise<
  ApiResult<{ source_path: string; output_path: string; output_bytes: number }>
> {
  return requestJson('/v1/media/video', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function runSummarizeEmailWorkflowApi(payload: {
  file_paths: string[];
  recipient: string;
  platform: CommPlatform;
}): Promise<ApiResult<{ task_id: string; approval_required: ApprovalRequest }>> {
  return requestJson('/v1/workflows/summarize-email', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function runBatchCompressWorkflowApi(payload: {
  image_paths: string[];
  output_dir: string;
  quality?: number;
}): Promise<ApiResult<{ task_id: string; approval_required: ApprovalRequest }>> {
  return requestJson('/v1/workflows/compress-images', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function listCommunicationAccounts(): Promise<
  ApiResult<CommunicationAccount[]>
> {
  return requestJson<CommunicationAccount[]>('/v1/communication/accounts');
}

export async function draftCommunicationApi(payload: {
  platform: CommPlatform;
  recipient: string;
  subject: string;
  instruction: string;
}): Promise<ApiResult<{ task_id: string; approval_required: ApprovalRequest }>> {
  return requestJson('/v1/communication/draft', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export async function checkUnreadMessagesApi(
  platform: CommPlatform,
  limit = 5,
): Promise<
  ApiResult<{
    platform: string;
    count: number;
    items: Array<{ sender: string; subject: string; snippet: string }>;
    summary: string;
  }>
> {
  return requestJson('/v1/communication/unread', {
    method: 'POST',
    body: JSON.stringify({ platform, limit }),
  });
}

export async function backupCloudSnapshotApi(payload?: {
  bucket_name?: string;
  endpoint_url?: string;
}): Promise<ApiResult<{ exported_at: string; targets: string[]; bytes: number }>> {
  return requestJson('/v1/cloud/backup', {
    method: 'POST',
    body: JSON.stringify(payload ?? {}),
  });
}

export async function saveCommCredentialApi(
  key: string,
  value: string,
): Promise<ApiResult<{ stored: string }>> {
  return requestJson('/v1/communication/credentials', {
    method: 'POST',
    body: JSON.stringify({ key, value }),
  });
}

export async function deleteCommCredentialApi(
  key: string,
): Promise<ApiResult<{ deleted: string }>> {
  return requestJson(
    `/v1/communication/credentials?key=${encodeURIComponent(key)}`,
    { method: 'DELETE' },
  );
}

export async function getSettingsApi(): Promise<ApiResult<AppSettings>> {
  return requestJson<AppSettings>('/v1/settings');
}

export async function updateSettingsApi(
  updates: Partial<
    Pick<
      AppSettings,
      | 'theme'
      | 'auto_index_authorized_folders'
      | 'privacy_redact_logs'
      | 'cloud_backup_enabled'
    >
  >,
): Promise<ApiResult<AppSettings>> {
  return requestJson<AppSettings>('/v1/settings', {
    method: 'PUT',
    body: JSON.stringify(updates),
  });
}

export async function getAuthSessionApi(): Promise<ApiResult<AuthSession>> {
  return requestJson<AuthSession>('/v1/auth/me');
}

export async function signUpApi(
  email: string,
  password: string,
  displayName?: string,
): Promise<ApiResult<AuthSession>> {
  const res = await requestJson<AuthSession>('/v1/auth/signup', {
    method: 'POST',
    body: JSON.stringify({ email, password, display_name: displayName }),
  });
  if (res.ok && res.data.access_token) {
    setWebAuthToken(res.data.access_token);
  }
  return res;
}

export async function loginApi(
  email: string,
  password: string,
): Promise<ApiResult<AuthSession>> {
  const res = await requestJson<AuthSession>('/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
  if (res.ok && res.data.access_token) {
    setWebAuthToken(res.data.access_token);
  }
  return res;
}

export async function logoutApi(): Promise<ApiResult<AuthSession>> {
  const res = await requestJson<AuthSession>('/v1/auth/logout', { method: 'POST' });
  setWebAuthToken(null);
  return res;
}

export async function syncHistoryApi(
  tasks: TaskRecord[],
  conversations: ChatMessage[],
): Promise<ApiResult<{ synced_tasks: number; synced_conversations: number }>> {
  return requestJson('/v1/history/sync', {
    method: 'POST',
    body: JSON.stringify({ tasks, conversations }),
  });
}

export async function listChatHistoryApi(
  sessionId = 'default',
): Promise<ApiResult<ChatMessage[]>> {
  const res = await requestJson<
    Array<{
      id: string;
      session_id?: string;
      role: 'user' | 'assistant' | 'system';
      content: string;
      created_at?: string;
      timestamp?: string;
    }>
  >('/v1/memory', {
    method: 'POST',
    body: JSON.stringify({ action: 'list', session_id: sessionId }),
  });
  if (!res.ok) return res;
  return {
    ok: true,
    data: res.data.map((m) => ({
      id: m.id,
      role: m.role,
      content: m.content,
      timestamp: m.timestamp ?? m.created_at ?? new Date().toISOString(),
    })),
  };
}

export async function clearChatHistoryApi(
  sessionId = 'default',
): Promise<ApiResult<{ cleared: boolean }>> {
  return requestJson('/v1/memory', {
    method: 'POST',
    body: JSON.stringify({ action: 'clear', session_id: sessionId }),
  });
}
