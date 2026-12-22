import { useCallback, useEffect, useState } from 'react';
import { ApprovalGateModal } from './components/ApprovalGateModal';
import { NeonPromptBar } from './components/NeonPromptBar';
import { Sidebar } from './components/Sidebar';
import { TopBar } from './components/TopBar';
import { useTheme } from './hooks/useTheme';
import { HomeDashboardPage } from './pages/HomeDashboardPage';
import { ModuleWorkspace } from './pages/ModuleWorkspace';
import {
  authorizeFolderApi,
  browseFolder,
  clearChatHistoryApi,
  getAuthSessionApi,
  getModelStatus,
  getSettingsApi,
  getSystemStatus,
  isTauriRuntime,
  listAuthorizedFolders,
  listChatHistoryApi,
  listCommunicationAccounts,
  listTasks,
  loadUniconModel,
  revokeFolderApi,
  searchKnowledgeBase,
  sendChatPrompt,
  submitApprovalDecision,
  unloadUniconModel,
  updateSettingsApi,
} from './services/api';
import {
  getDesktopBackendStatus,
  listNativeFolderEntries,
  openNativeAuthorizedFile,
  pickAuthorizedFolderNative,
  restartDesktopBackend,
  revokeNativeFolder,
  setNativeFolderAccess,
} from './services/tauriBridge';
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
  SystemStatusSnapshot,
  TaskRecord,
  ThemeMode,
} from './types/epino';

export function App() {
  const { theme, setTheme } = useTheme();
  const [activeModule, setActiveModule] = useState<ModuleId>('home');
  const [searchQuery, setSearchQuery] = useState('');
  const [promptInput, setPromptInput] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [systemStatus, setSystemStatus] = useState<SystemStatusSnapshot | null>(null);
  const [modelStatus, setModelStatus] = useState<ModelStatusResponse | null>(null);
  const [backendError, setBackendError] = useState<EpinoError | null>(null);
  const [tasks, setTasks] = useState<TaskRecord[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [folders, setFolders] = useState<AuthorizedFolder[]>([]);
  const [filesByFolder, setFilesByFolder] = useState<Record<string, FileEntry[]>>({});
  const [searchHits, setSearchHits] = useState<SearchHit[]>([]);
  const [commAccounts, setCommAccounts] = useState<CommunicationAccount[]>([]);
  const [pendingApproval, setPendingApproval] = useState<ApprovalRequest | null>(null);
  const [authSession, setAuthSession] = useState<AuthSession | null>(null);

  const [settings, setSettings] = useState<AppSettings>({
    theme,
    model_dir: 'models/unicon-2.0/',
    local_data_dir: 'local_data/',
    auto_index_authorized_folders: false,
    privacy_redact_logs: true,
    cloud_backup_enabled: false,
  });

  const refreshBackendState = useCallback(async (allowTauriRestart = true) => {
    let statusRes = await getSystemStatus();
    if (!statusRes.ok && allowTauriRestart && isTauriRuntime()) {
      const desk = await getDesktopBackendStatus();
      if (!desk?.listening) {
        await restartDesktopBackend();
      }
      await new Promise((resolve) => setTimeout(resolve, 1000));
      statusRes = await getSystemStatus();
    }

    const [modelRes, tasksRes, foldersRes, commsRes, settingsRes, authRes, chatRes] =
      await Promise.all([
        getModelStatus(),
        listTasks(),
        listAuthorizedFolders(),
        listCommunicationAccounts(),
        getSettingsApi(),
        getAuthSessionApi(),
        listChatHistoryApi(),
      ]);

    if (statusRes.ok) {
      setSystemStatus(statusRes.data);
      setBackendError(null);
    } else {
      setSystemStatus(null);
      setBackendError(statusRes.error);
    }

    if (modelRes.ok) setModelStatus(modelRes.data);
    if (tasksRes.ok) setTasks(tasksRes.data);
    if (foldersRes.ok) setFolders(foldersRes.data);
    if (commsRes.ok) setCommAccounts(commsRes.data);
    if (settingsRes.ok) {
      setSettings(settingsRes.data);
      setTheme(settingsRes.data.theme);
    }
    if (authRes.ok) setAuthSession(authRes.data);
    if (chatRes.ok) setMessages(chatRes.data);
  }, [setTheme]);

  useEffect(() => {
    void refreshBackendState();
  }, [refreshBackendState]);

  const handleThemeChange = (mode: ThemeMode) => {
    setTheme(mode);
    setSettings((prev) => ({ ...prev, theme: mode }));
    void updateSettingsApi({ theme: mode });
  };

  const handlePromptSubmit = async (prompt: string) => {
    setIsSubmitting(true);
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: prompt,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setPromptInput('');
    setActiveModule('ai-assistant');

    const res = await sendChatPrompt(prompt);
    if (res.ok) {
      setBackendError(null);
      const assistantMsg: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: res.data.reply,
        timestamp: new Date().toISOString(),
        plan_steps: res.data.plan_steps,
        tools_used: res.data.tools_used,
      };
      setMessages((prev) => [...prev, assistantMsg]);
      if (res.data.approval_required) {
        setPendingApproval(res.data.approval_required);
      }
      if (res.data.task) {
        setTasks((prev) => [res.data.task!, ...prev]);
      }
    } else {
      setBackendError(res.error);
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          content: res.error.user_message,
          timestamp: new Date().toISOString(),
          error: res.error,
        },
      ]);
    }
    setIsSubmitting(false);
  };

  const handleApprovalAction = async (
    token: string,
    approved: boolean,
    editedBody?: string,
  ) => {
    setIsSubmitting(true);
    const res = await submitApprovalDecision(token, approved, editedBody);
    if (res.ok) {
      setPendingApproval(null);
      setTasks((prev) => [
        res.data.task,
        ...prev.filter((t) => t.id !== res.data.task.id),
      ]);
      setMessages((prev) => [
        ...prev,
        {
          id: `exec-${Date.now()}`,
          role: 'assistant',
          content: res.data.result_message,
          timestamp: new Date().toISOString(),
        },
      ]);
    } else {
      setBackendError(res.error);
    }
    setIsSubmitting(false);
  };

  const handleAuthorizeFolder = async (manualPath?: string) => {
    let targetPath = manualPath;
    if (!targetPath && isTauriRuntime()) {
      const picked = await pickAuthorizedFolderNative();
      if (!picked) return;
      targetPath = picked.path;
      setFolders((prev) => [picked, ...prev.filter((f) => f.path !== picked.path)]);
    }
    if (!targetPath) return;

    const res = await authorizeFolderApi(targetPath, true);
    if (res.ok) {
      setFolders((prev) => [res.data, ...prev.filter((f) => f.path !== res.data.path)]);
    } else {
      setBackendError(res.error);
    }
  };

  const handleRevokeFolder = async (path: string) => {
    if (isTauriRuntime()) {
      await revokeNativeFolder(path);
    }
    const res = await revokeFolderApi(path);
    if (res.ok) {
      setFolders((prev) => prev.filter((f) => f.path !== path));
      setFilesByFolder((prev) => {
        const next = { ...prev };
        delete next[path];
        return next;
      });
    } else if (!isTauriRuntime()) {
      setBackendError(res.error);
    }
  };

  const handleToggleFolderReadOnly = async (path: string, nextReadOnly: boolean) => {
    if (isTauriRuntime()) {
      await setNativeFolderAccess(path, nextReadOnly);
    }
    const res = await authorizeFolderApi(path, nextReadOnly);
    if (res.ok) {
      setFolders((prev) => [res.data, ...prev.filter((f) => f.path !== res.data.path)]);
    } else {
      setBackendError(res.error);
    }
  };

  return (
    <div className="h-screen overflow-hidden neon-frame font-body antialiased flex flex-col p-1.5">
      <div className="w-full flex-1 min-h-0 flex flex-row gap-2 items-stretch">
        <Sidebar activeModule={activeModule} onSelectModule={setActiveModule} />

        <div className="flex-1 h-full flex flex-col gap-2 min-w-0 min-h-0">
          <main className="flex-1 min-h-0 overflow-y-auto neon-scroll pr-1 flex flex-col gap-2">
            <TopBar
              activeModule={activeModule}
              searchQuery={searchQuery}
              onSearchChange={setSearchQuery}
              theme={theme}
              onThemeChange={handleThemeChange}
              pendingApprovalCount={pendingApproval ? 1 : 0}
              onOpenNotifications={() => setActiveModule('task-history')}
              authSession={authSession}
              onOpenAccount={() => setActiveModule('cloud-storage')}
            />

            {activeModule === 'home' ? (
              <HomeDashboardPage
                onSelectModule={setActiveModule}
                onPrefillPrompt={(text, target) => {
                  setPromptInput(text);
                  if (target) setActiveModule(target);
                  document.getElementById('neon-prompt-input')?.focus();
                }}
                systemStatus={systemStatus}
                modelStatus={modelStatus}
                tasks={tasks}
                searchQuery={searchQuery}
              />
            ) : (
              <ModuleWorkspace
                moduleId={activeModule}
                backendError={backendError}
                onError={(err) => setBackendError(err)}
                onRetryStatus={() => void refreshBackendState()}
                messages={messages}
                onClearMessages={() => {
                  setMessages([]);
                  void clearChatHistoryApi();
                }}
                tasks={tasks}
                folders={folders}
                filesByFolder={filesByFolder}
                onAuthorizeFolder={(manual) => void handleAuthorizeFolder(manual)}
                onToggleFolderReadOnly={(path, nextReadOnly) =>
                  void handleToggleFolderReadOnly(path, nextReadOnly)
                }
                onRevokeFolder={(path) => void handleRevokeFolder(path)}
                onSelectFolderBrowse={(path) => {
                  if (isTauriRuntime()) {
                    void listNativeFolderEntries(path).then((entries) => {
                      if (entries) {
                        setFilesByFolder((prev) => ({ ...prev, [path]: entries }));
                      }
                    });
                    return;
                  }
                  void browseFolder(path).then((res) => {
                    if (res.ok) {
                      setFilesByFolder((prev) => ({ ...prev, [path]: res.data }));
                    } else {
                      setBackendError(res.error);
                    }
                  });
                }}
                onOpenFile={(path) => void openNativeAuthorizedFile(path)}
                modelStatus={modelStatus}
                onLoadModel={() => {
                  void loadUniconModel().then((res) => {
                    if (res.ok) setModelStatus(res.data);
                    else setBackendError(res.error);
                  });
                }}
                onUnloadModel={() => {
                  void unloadUniconModel().then((res) => {
                    if (res.ok) setModelStatus(res.data);
                    else setBackendError(res.error);
                  });
                }}
                searchHits={searchHits}
                onSearchKb={(q) => {
                  void searchKnowledgeBase(q).then((res) => {
                    if (res.ok) setSearchHits(res.data);
                    else setBackendError(res.error);
                  });
                }}
                onRefreshState={() => void refreshBackendState()}
                commAccounts={commAccounts}
                onRequireApproval={(req) => setPendingApproval(req)}
                settings={{ ...settings, theme }}
                onUpdateSettings={(next) => {
                  setSettings((prev) => ({ ...prev, ...next }));
                  void updateSettingsApi(next);
                }}
                onThemeChange={handleThemeChange}
                authSession={authSession}
                onAuthChange={setAuthSession}
              />
            )}
          </main>

          <NeonPromptBar
            value={promptInput}
            onChange={setPromptInput}
            onSubmit={(p) => void handlePromptSubmit(p)}
            onAttachClick={() => setActiveModule('my-files')}
            onVoiceClick={() => setActiveModule('media-studio')}
            isSubmitting={isSubmitting}
          />
        </div>
      </div>

      <ApprovalGateModal
        request={pendingApproval}
        isSubmitting={isSubmitting}
        onApprove={(token, edited) => void handleApprovalAction(token, true, edited)}
        onCancel={(token) => void handleApprovalAction(token, false)}
      />
    </div>
  );
}
export default App;
