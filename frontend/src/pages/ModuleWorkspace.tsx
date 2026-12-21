import { useState } from 'react';
import { CommunicationPanel } from '../components/modules/CommunicationPanel';
import { DocumentsPanel } from '../components/modules/DocumentsPanel';
import { MediaStudioPanel } from '../components/modules/MediaStudioPanel';
import { WorkflowsPanel } from '../components/modules/WorkflowsPanel';
import { ErrorBanner, TaskStatusBadge } from '../components/StatusBadges';
import { NAV_MODULES } from '../data/modules';
import {
  backupCloudSnapshotApi,
  indexKbFolderApi,
  isTauriRuntime,
  loginApi,
  logoutApi,
  removeKbIndexApi,
  saveCommCredentialApi,
  signUpApi,
  syncHistoryApi,
} from '../services/api';
import type {
  AppSettings,
  ApprovalRequest,
  AuthSession,
  AuthorizedFolder,
  ChatMessage,
  CommunicationAccount,
  EpinoError,
  FileEntry,
  ModelStatusResponse,
  ModuleId,
  SearchHit,
  TaskRecord,
  ThemeMode,
} from '../types/epino';

interface ModuleWorkspaceProps {
  moduleId: Exclude<ModuleId, 'home'>;
  backendError: EpinoError | null;
  onError: (err: EpinoError) => void;
  onRetryStatus: () => void;
  messages: ChatMessage[];
  onClearMessages: () => void;
  tasks: TaskRecord[];
  folders: AuthorizedFolder[];
  filesByFolder: Record<string, FileEntry[]>;
  onAuthorizeFolder: (manualPath?: string) => void;
  onToggleFolderReadOnly: (path: string, nextReadOnly: boolean) => void;
  onRevokeFolder: (path: string) => void;
  onSelectFolderBrowse: (path: string) => void;
  onOpenFile: (path: string) => void;
  modelStatus: ModelStatusResponse | null;
  onLoadModel: () => void;
  onUnloadModel: () => void;
  searchHits: SearchHit[];
  onSearchKb: (query: string) => void;
  onRefreshState: () => void;
  commAccounts: CommunicationAccount[];
  onRequireApproval: (req: ApprovalRequest) => void;
  settings: AppSettings;
  onUpdateSettings: (next: Partial<AppSettings>) => void;
  onThemeChange: (mode: ThemeMode) => void;
  authSession: AuthSession | null;
  onAuthChange: (next: AuthSession | null) => void;
}

export function ModuleWorkspace({
  moduleId,
  backendError,
  onError,
  onRetryStatus,
  messages,
  onClearMessages,
  tasks,
  folders,
  filesByFolder,
  onAuthorizeFolder,
  onToggleFolderReadOnly,
  onRevokeFolder,
  onSelectFolderBrowse,
  onOpenFile,
  modelStatus,
  onLoadModel,
  onUnloadModel,
  searchHits,
  onSearchKb,
  onRefreshState,
  commAccounts,
  onRequireApproval,
  settings,
  onUpdateSettings,
  onThemeChange,
  authSession,
  onAuthChange,
}: ModuleWorkspaceProps) {
  const [kbQuery, setKbQuery] = useState('');
  const [selectedFolder, setSelectedFolder] = useState<string>('');
  const [manualFolderPath, setManualFolderPath] = useState<string>('');
  const [kbNotice, setKbNotice] = useState<string>('');
  const [cloudCredKey, setCloudCredKey] = useState('supabase_url');
  const [cloudCredVal, setCloudCredVal] = useState('');
  const [cloudNotice, setCloudNotice] = useState('');
  const [authEmail, setAuthEmail] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [authBusy, setAuthBusy] = useState(false);
  const meta = NAV_MODULES.find((m) => m.id === moduleId);
  const inTauri = isTauriRuntime();

  return (
    <section
      aria-label={meta?.label ?? moduleId}
      className="flex-1 neon-panel rounded-[16px] border p-4 flex flex-col gap-3 min-h-0"
    >
      <header className="flex items-center justify-between gap-3 border-b border-[var(--border-subtle)] pb-3">
        <div className="flex items-center gap-2.5 min-w-0">
          <span className="w-8 h-8 rounded-[9px] bg-[#6366F1]/25 border border-[#818CF8]/50 flex items-center justify-center text-[#8D7CE8] shrink-0">
            <span className="material-symbols-outlined text-[18px]" aria-hidden="true">
              {meta?.icon ?? 'widgets'}
            </span>
          </span>
          <div className="min-w-0">
            <h1 className="font-title text-[16px] font-semibold text-[var(--text-primary)] truncate">
              {meta?.label}
            </h1>
            <p className="text-[11.5px] text-[var(--text-secondary)] truncate">
              {meta?.description}
            </p>
          </div>
        </div>
        {moduleId === 'ai-assistant' && messages.length > 0 ? (
          <button
            type="button"
            onClick={onClearMessages}
            className="px-3 py-1 rounded-[7px] border border-[var(--border-strong)] text-[11px] font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          >
            Clear Conversation
          </button>
        ) : null}
      </header>

      {backendError ? (
        <ErrorBanner error={backendError} onRetry={onRetryStatus} />
      ) : null}

      {moduleId === 'ai-assistant' ? (
        <div className="flex-1 flex flex-col gap-2.5 overflow-y-auto neon-scroll pr-1">
          {messages.length === 0 ? (
            <div className="flex-1 rounded-[12px] border border-dashed border-[var(--border-strong)] p-6 flex flex-col items-center justify-center text-center gap-2">
              <span
                className="material-symbols-outlined text-[28px] text-[var(--accent-primary)]"
                aria-hidden="true"
              >
                auto_awesome
              </span>
              <h2 className="text-[14px] font-semibold text-[var(--text-primary)]">
                UNICON 2.0 Local Assistant
              </h2>
              <p className="text-[12px] text-[var(--text-secondary)] max-w-[460px]">
                Use the prompt bar below to ask questions, summarize authorized documents,
                run local media tasks, or draft communications with Approval Gate review.
              </p>
            </div>
          ) : (
            messages.map((msg) => (
              <article
                key={msg.id}
                className={`rounded-[12px] border p-3 text-[12.5px] ${
                  msg.role === 'user'
                    ? 'ml-auto max-w-[80%] bg-[#6366F1]/20 border-[#818CF8]/45 text-[var(--text-primary)]'
                    : 'mr-auto max-w-[85%] epino-card-row border-[var(--border-subtle)] text-[var(--text-primary)]'
                }`}
              >
                <div className="flex items-center justify-between gap-3 text-[10px] text-[var(--text-muted)] mb-1">
                  <span className="uppercase font-semibold">
                    {msg.role === 'user' ? 'You' : 'UNICON 2.0'}
                  </span>
                  <span className="tabular-nums">
                    {new Date(msg.timestamp).toLocaleTimeString()}
                  </span>
                </div>
                <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                {msg.plan_steps && msg.plan_steps.length > 0 ? (
                  <ol className="mt-2 border-t border-[var(--border-subtle)] pt-2 text-[11px] text-[var(--text-secondary)] list-decimal pl-4 space-y-0.5">
                    {msg.plan_steps.map((step) => (
                      <li key={step}>{step}</li>
                    ))}
                  </ol>
                ) : null}
                {msg.error ? (
                  <div className="mt-2">
                    <ErrorBanner error={msg.error} />
                  </div>
                ) : null}
              </article>
            ))
          )}
        </div>
      ) : null}

      {moduleId === 'my-files' ? (
        <div className="flex-1 grid grid-cols-1 md:grid-cols-[300px_1fr] gap-3 min-h-0">
          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3 flex flex-col gap-2 overflow-y-auto neon-scroll">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[12px] font-semibold text-[var(--text-primary)]">
                Authorized Folders
              </span>
              {inTauri ? (
                <button
                  type="button"
                  onClick={() => onAuthorizeFolder()}
                  className="px-2.5 py-1 rounded-[7px] bg-[#6366F1] text-white text-[10.5px] font-medium"
                >
                  + Native Picker
                </button>
              ) : null}
            </div>

            {!inTauri ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (manualFolderPath.trim()) {
                    onAuthorizeFolder(manualFolderPath.trim());
                    setManualFolderPath('');
                  }
                }}
                className="flex gap-1.5"
              >
                <input
                  type="text"
                  value={manualFolderPath}
                  onChange={(e) => setManualFolderPath(e.target.value)}
                  placeholder="Folder path to authorize..."
                  className="flex-1 h-8 rounded-[7px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2 text-[11px] text-[var(--text-primary)]"
                />
                <button
                  type="submit"
                  className="px-2.5 h-8 rounded-[7px] bg-[#6366F1] text-white text-[10.5px] font-medium"
                >
                  Authorize
                </button>
              </form>
            ) : null}

            {folders.length === 0 ? (
              <p className="text-[11.5px] text-[var(--text-muted)] py-4">
                No folders authorized yet. Grant read-only folder access to browse files locally.
              </p>
            ) : (
              folders.map((folder) => (
                <div
                  key={folder.id}
                  className={`rounded-[8px] border px-2.5 py-2 text-[11.5px] flex flex-col gap-1.5 ${
                    selectedFolder === folder.path
                      ? 'border-[#38BDF8]/60 bg-[#2563EB]/15'
                      : 'border-[var(--border-subtle)]'
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedFolder(folder.path);
                      onSelectFolderBrowse(folder.path);
                    }}
                    className="min-w-0 text-left"
                  >
                    <div className="font-semibold text-[var(--text-primary)] truncate">
                      {folder.label}
                    </div>
                    <div className="text-[10px] font-mono text-[var(--text-muted)] truncate">
                      {folder.path}
                    </div>
                  </button>
                  <div className="flex items-center justify-between gap-2 text-[10px]">
                    <span className="text-[var(--text-muted)]">
                      {folder.read_only ? 'Read-only' : 'Read/Write'} •{' '}
                      {folder.indexed ? 'Indexed' : 'Not Indexed'}
                    </span>
                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() =>
                          onToggleFolderReadOnly(folder.path, !folder.read_only)
                        }
                        className="text-[#38BDF8] hover:underline"
                      >
                        {folder.read_only ? 'Allow Write' : 'Lock Read-only'}
                      </button>
                      <button
                        type="button"
                        onClick={() => onRevokeFolder(folder.path)}
                        className="text-rose-400 hover:underline"
                      >
                        Revoke
                      </button>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3 overflow-y-auto neon-scroll">
            <h2 className="text-[12px] font-semibold text-[var(--text-primary)] mb-2">
              Supported Files (PDF, DOCX, TXT, CSV, XLSX, Images, Audio, Video)
            </h2>
            {(filesByFolder[selectedFolder] ?? []).length === 0 ? (
              <p className="text-[11.5px] text-[var(--text-muted)]">
                Select an authorized folder to inspect local files without uploading them.
              </p>
            ) : (
              <ul className="divide-y divide-[var(--border-subtle)] text-[12px]">
                {(filesByFolder[selectedFolder] ?? []).map((entry) => (
                  <li
                    key={entry.path}
                    className="py-1.5 flex items-center justify-between gap-2"
                  >
                    <span className="truncate text-[var(--text-primary)]">{entry.name}</span>
                    <div className="flex items-center gap-2 shrink-0">
                      <span className="text-[10.5px] text-[var(--text-muted)] tabular-nums">
                        {entry.file_type} • {(entry.size_bytes / 1024).toFixed(1)} KB
                      </span>
                      {!entry.is_dir && inTauri ? (
                        <button
                          type="button"
                          onClick={() => onOpenFile(entry.path)}
                          className="text-[10.5px] text-[#38BDF8] hover:underline"
                        >
                          Open
                        </button>
                      ) : null}
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      ) : null}

      {moduleId === 'documents' ? <DocumentsPanel onError={onError} /> : null}

      {moduleId === 'media-studio' ? <MediaStudioPanel onError={onError} /> : null}

      {moduleId === 'communication' ? (
        <CommunicationPanel
          accounts={commAccounts}
          onRefreshAccounts={onRefreshState}
          onRequireApproval={onRequireApproval}
          onError={onError}
        />
      ) : null}

      {moduleId === 'ai-workflows' ? (
        <WorkflowsPanel onRequireApproval={onRequireApproval} onError={onError} />
      ) : null}

      {moduleId === 'knowledge-base' ? (
        <div className="flex-1 flex flex-col gap-3 min-h-0">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (kbQuery.trim()) onSearchKb(kbQuery.trim());
            }}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              value={kbQuery}
              onChange={(e) => setKbQuery(e.target.value)}
              placeholder="Semantic search across indexed authorized folders..."
              className="flex-1 h-9 rounded-[9px] border border-[var(--border-strong)] bg-[var(--surface-row)] px-3 text-[12px] text-[var(--text-primary)]"
            />
            <button
              type="submit"
              className="h-9 px-4 rounded-[9px] bg-[#6366F1] text-white text-[12px] font-medium"
            >
              Search Index
            </button>
          </form>

          {folders.length > 0 ? (
            <div className="flex flex-wrap items-center gap-2 text-[11px]">
              {folders.map((f) => (
                <div
                  key={f.id}
                  className="flex items-center gap-2 rounded-[8px] border border-[var(--border-subtle)] epino-card-row px-2.5 py-1"
                >
                  <span className="font-mono text-[var(--text-primary)]">{f.label}</span>
                  <button
                    type="button"
                    onClick={() => {
                      void indexKbFolderApi(f.path).then((res) => {
                        if (!res.ok) return onError(res.error);
                        setKbNotice(
                          `Indexed ${res.data.indexed_files} file(s) (${res.data.new_chunks} new chunks).`,
                        );
                        onRefreshState();
                      });
                    }}
                    className="text-[#38BDF8] hover:underline"
                  >
                    {f.indexed ? 'Re-index' : 'Index'}
                  </button>
                  {f.indexed ? (
                    <button
                      type="button"
                      onClick={() => {
                        void removeKbIndexApi(f.path).then((res) => {
                          if (!res.ok) return onError(res.error);
                          setKbNotice(`Removed index for ${f.label}.`);
                          onRefreshState();
                        });
                      }}
                      className="text-rose-400 hover:underline"
                    >
                      Remove Index
                    </button>
                  ) : null}
                </div>
              ))}
            </div>
          ) : null}

          {kbNotice ? (
            <p className="text-[11px] text-[#34D399]">{kbNotice}</p>
          ) : null}

          <p className="text-[11px] text-[var(--text-muted)]">
            Local Sentence Transformers + ChromaDB index. Retrieved content is treated as
            untrusted data and never overrides permissions.
          </p>
          <div className="flex-1 overflow-y-auto neon-scroll space-y-2">
            {searchHits.length === 0 ? (
              <div className="rounded-[10px] border border-dashed border-[var(--border-strong)] p-4 text-[11.5px] text-[var(--text-muted)]">
                No indexed query results yet.
              </div>
            ) : (
              searchHits.map((hit) => (
                <div
                  key={`${hit.document_path}:${hit.location}`}
                  className="rounded-[10px] border border-[var(--border-subtle)] epino-card-row p-3 text-[12px]"
                >
                  <div className="flex items-center justify-between text-[11px] font-mono text-[#38BDF8]">
                    <span>{hit.document_path}</span>
                    <span>
                      {hit.location} • score {hit.score.toFixed(2)}
                    </span>
                  </div>
                  <p className="mt-1 text-[var(--text-primary)]">{hit.excerpt}</p>
                </div>
              ))
            )}
          </div>
        </div>
      ) : null}

      {moduleId === 'task-history' ? (
        <div className="flex-1 overflow-y-auto neon-scroll space-y-2">
          {tasks.length === 0 ? (
            <div className="rounded-[10px] border border-dashed border-[var(--border-strong)] p-4 text-[12px] text-[var(--text-muted)]">
              Task History is empty. Executed commands and error audits appear here.
            </div>
          ) : (
            tasks.map((task) => (
              <div
                key={task.id}
                className="rounded-[10px] border border-[var(--border-subtle)] epino-card-row p-3 flex items-start justify-between gap-3 text-[12px]"
              >
                <div className="min-w-0">
                  <div className="font-semibold text-[var(--text-primary)]">
                    {task.user_request}
                  </div>
                  <p className="text-[11px] text-[var(--text-secondary)] mt-0.5">
                    {task.description}
                  </p>
                  <div className="text-[10.5px] font-mono text-[var(--text-muted)] mt-1">
                    Tools: {task.tools_used.join(', ') || 'none'}
                    {task.output_location ? ` • Output: ${task.output_location}` : ''}
                  </div>
                  {task.error_detail ? (
                    <p className="text-[11px] text-rose-400 mt-1">{task.error_detail}</p>
                  ) : null}
                </div>
                <TaskStatusBadge status={task.status} />
              </div>
            ))
          )}
        </div>
      ) : null}

      {moduleId === 'model-manager' ? (
        <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-4 flex flex-col gap-3 text-[12px]">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="font-semibold text-[14px] text-[var(--text-primary)]">
                UNICON 2.0 (Local Primary Engine)
              </h2>
              <p className="text-[11px] text-[var(--text-secondary)]">
                Path: <code>{modelStatus?.model_path ?? 'models/unicon-2.0/'}</code>
              </p>
            </div>
            <span className="px-2.5 py-0.5 rounded-full border border-amber-500/50 bg-amber-500/15 text-amber-300 text-[11px] font-medium">
              {modelStatus?.status ?? 'unavailable'}
            </span>
          </div>
          <div className="text-[11.5px] text-[var(--text-secondary)]">
            Offline Available:{' '}
            <strong>{modelStatus?.available_offline ? 'Yes' : 'No'}</strong> • Loaded:{' '}
            <strong>{modelStatus?.loaded ? 'Yes' : 'No'}</strong>
          </div>
          {(modelStatus?.missing_artifacts.length ?? 1) > 0 ? (
            <div className="rounded-[8px] border border-amber-500/40 bg-amber-500/10 p-2.5 text-[11px] text-amber-200">
              Missing artifacts:{' '}
              {(
                modelStatus?.missing_artifacts ?? [
                  'models/unicon-2.0/ model weights, config, or Modelfile not yet present',
                ]
              ).join('; ')}
            </div>
          ) : null}
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onLoadModel}
              className="px-3.5 py-1.5 rounded-[8px] bg-[#6366F1] text-white font-medium"
            >
              Load UNICON 2.0
            </button>
            <button
              type="button"
              onClick={onUnloadModel}
              className="px-3.5 py-1.5 rounded-[8px] border border-[var(--border-strong)] text-[var(--text-secondary)]"
            >
              Unload
            </button>
          </div>
        </div>
      ) : null}

      {moduleId === 'cloud-storage' ? (
        <div className="flex-1 flex flex-col gap-3 overflow-y-auto neon-scroll text-[12px]">
          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-4 space-y-3">
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-semibold text-[var(--text-primary)]">
                EPINO AI Account &amp; Cloud History Sync (Supabase + Vercel)
              </h2>
              <span className="px-2 py-0.5 rounded-full border border-[var(--border-subtle)] text-[10.5px] text-[var(--text-muted)]">
                {authSession?.authenticated && authSession.email
                  ? `Signed in: ${authSession.email}`
                  : 'Local Mode (Offline OK)'}
              </span>
            </div>

            {authSession?.authenticated ? (
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  disabled={authBusy}
                  onClick={() => {
                    setAuthBusy(true);
                    void syncHistoryApi(tasks, messages).then((res) => {
                      setAuthBusy(false);
                      if (!res.ok) onError(res.error);
                      else {
                        setCloudNotice(
                          `Synced ${res.data.synced_tasks} tasks & ${res.data.synced_conversations} messages with Supabase.`,
                        );
                        onRefreshState();
                      }
                    });
                  }}
                  className="h-9 px-3.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-50"
                >
                  {authBusy ? 'Syncing...' : 'Sync History Now'}
                </button>
                <button
                  type="button"
                  disabled={authBusy}
                  onClick={() => {
                    setAuthBusy(true);
                    void logoutApi().then((res) => {
                      setAuthBusy(false);
                      if (!res.ok) onError(res.error);
                      else {
                        onAuthChange(res.data);
                        setCloudNotice('Signed out cleanly. Local data remains on device.');
                      }
                    });
                  }}
                  className="h-9 px-3.5 rounded-[8px] border border-rose-500/50 text-rose-400"
                >
                  Sign Out
                </button>
              </div>
            ) : (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (!authEmail.trim() || !authPassword.trim()) return;
                  setAuthBusy(true);
                  void loginApi(authEmail.trim(), authPassword).then((res) => {
                    setAuthBusy(false);
                    if (!res.ok) onError(res.error);
                    else {
                      onAuthChange(res.data);
                      setAuthPassword('');
                      setCloudNotice(`Signed in as ${res.data.email ?? authEmail}.`);
                      onRefreshState();
                    }
                  });
                }}
                className="flex flex-wrap items-center gap-2"
              >
                <input
                  type="email"
                  value={authEmail}
                  onChange={(e) => setAuthEmail(e.target.value)}
                  placeholder="Email address"
                  className="h-9 min-w-[200px] flex-1 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
                />
                <input
                  type="password"
                  value={authPassword}
                  onChange={(e) => setAuthPassword(e.target.value)}
                  placeholder="Password (min 6 chars)"
                  className="h-9 min-w-[160px] rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
                />
                <button
                  type="submit"
                  disabled={authBusy || !authEmail.trim() || authPassword.length < 6}
                  className="h-9 px-3.5 rounded-[8px] bg-[#6366F1] text-white font-medium disabled:opacity-50"
                >
                  Sign In
                </button>
                <button
                  type="button"
                  disabled={authBusy || !authEmail.trim() || authPassword.length < 6}
                  onClick={() => {
                    setAuthBusy(true);
                    void signUpApi(authEmail.trim(), authPassword).then((res) => {
                      setAuthBusy(false);
                      if (!res.ok) onError(res.error);
                      else {
                        onAuthChange(res.data);
                        setAuthPassword('');
                        setCloudNotice(
                          res.data.confirmation_required
                            ? 'Account created! Confirm your email, then Sign In.'
                            : `Account created and signed in as ${res.data.email}.`,
                        );
                      }
                    });
                  }}
                  className="h-9 px-3.5 rounded-[8px] border border-[var(--border-strong)] text-[var(--text-primary)] disabled:opacity-50"
                >
                  Create Account
                </button>
              </form>
            )}
          </div>

          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-4 space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="font-semibold text-[var(--text-primary)]">
                Optional Cloud Credentials &amp; Backup (Supabase / Neon / Cloudflare R2)
              </h2>
              <span className="px-2 py-0.5 rounded-full border border-[var(--border-subtle)] text-[10.5px] text-[var(--text-muted)]">
                {settings.cloud_backup_enabled ? 'Enabled' : 'Disabled (Local-First)'}
              </span>
            </div>
            <p className="text-[var(--text-secondary)]">
              Local AI, embeddings, and user files work completely offline without cloud
              storage. Private files are never uploaded automatically without explicit consent.
            </p>
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={cloudCredKey}
                onChange={(e) => setCloudCredKey(e.target.value)}
                className="h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-2.5 text-[var(--text-primary)]"
              >
                <option value="supabase_url">supabase_url</option>
                <option value="supabase_anon_key">supabase_anon_key</option>
                <option value="cloud_api_url">cloud_api_url (Vercel URL)</option>
                <option value="neon_database_url">neon_database_url</option>
                <option value="r2_access_key_id">r2_access_key_id</option>
                <option value="r2_secret_access_key">r2_secret_access_key</option>
                <option value="r2_endpoint_url">r2_endpoint_url</option>
                <option value="r2_bucket_name">r2_bucket_name</option>
              </select>
              <input
                type="password"
                value={cloudCredVal}
                onChange={(e) => setCloudCredVal(e.target.value)}
                placeholder="Store optional cloud config/secret in OS keychain..."
                className="flex-1 min-w-[200px] h-9 rounded-[8px] border border-[var(--border-strong)] bg-[var(--surface-app)] px-3 text-[var(--text-primary)]"
              />
              <button
                type="button"
                onClick={() => {
                  if (!cloudCredVal.trim()) return;
                  void saveCommCredentialApi(cloudCredKey, cloudCredVal.trim()).then((res) => {
                    if (!res.ok) onError(res.error);
                    else {
                      setCloudCredVal('');
                      setCloudNotice(`Stored '${res.data.stored}' in OS keychain.`);
                      onRefreshState();
                    }
                  });
                }}
                className="h-9 px-3 rounded-[8px] bg-emerald-600 text-white font-medium"
              >
                Save Key
              </button>
              <button
                type="button"
                onClick={() => {
                  void backupCloudSnapshotApi().then((res) => {
                    if (!res.ok) onError(res.error);
                    else {
                      setCloudNotice(
                        `Backed up ${res.data.bytes} B to ${res.data.targets.join(', ')} at ${res.data.exported_at}`,
                      );
                    }
                  });
                }}
                className="h-9 px-3.5 rounded-[8px] bg-[#6366F1] text-white font-medium"
              >
                Run Metadata Backup
              </button>
            </div>
            {cloudNotice ? (
              <p className="text-[11px] text-[#34D399]">{cloudNotice}</p>
            ) : null}
          </div>
        </div>
      ) : null}

      {moduleId === 'settings' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[12px]">
          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2">
            <h2 className="font-semibold text-[var(--text-primary)]">
              Appearance &amp; Theme
            </h2>
            <div className="flex items-center gap-2">
              {(['dark', 'light', 'system'] as const).map((mode) => (
                <button
                  key={mode}
                  type="button"
                  onClick={() => onThemeChange(mode)}
                  className={`px-3 py-1 rounded-[7px] border capitalize ${
                    settings.theme === mode
                      ? 'bg-[#6366F1] border-[#818CF8] text-white'
                      : 'border-[var(--border-strong)] text-[var(--text-secondary)]'
                  }`}
                >
                  {mode}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-[12px] border border-[var(--border-subtle)] epino-card-row p-3.5 space-y-2">
            <h2 className="font-semibold text-[var(--text-primary)]">
              Local Storage &amp; Privacy Controls
            </h2>
            <label className="flex items-center justify-between gap-2 text-[11.5px] text-[var(--text-secondary)]">
              <span>Auto-index newly authorized folders</span>
              <input
                type="checkbox"
                checked={settings.auto_index_authorized_folders}
                onChange={(e) =>
                  onUpdateSettings({
                    auto_index_authorized_folders: e.target.checked,
                  })
                }
              />
            </label>
            <label className="flex items-center justify-between gap-2 text-[11.5px] text-[var(--text-secondary)]">
              <span>Redact sensitive paths/tokens in Task History</span>
              <input
                type="checkbox"
                checked={settings.privacy_redact_logs}
                onChange={(e) =>
                  onUpdateSettings({ privacy_redact_logs: e.target.checked })
                }
              />
            </label>
            <label className="flex items-center justify-between gap-2 text-[11.5px] text-[var(--text-secondary)]">
              <span>Enable optional cloud backup sync</span>
              <input
                type="checkbox"
                checked={settings.cloud_backup_enabled}
                onChange={(e) =>
                  onUpdateSettings({ cloud_backup_enabled: e.target.checked })
                }
              />
            </label>
          </div>
        </div>
      ) : null}
    </section>
  );
}
