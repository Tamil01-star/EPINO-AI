import type { AuthorizedFolder, FileEntry } from '../types/epino';
import { isTauriRuntime } from './api';

interface TauriCoreApi {
  invoke: <T>(cmd: string, args?: Record<string, unknown>) => Promise<T>;
}

async function getInvoke(): Promise<TauriCoreApi['invoke'] | null> {
  if (!isTauriRuntime()) return null;
  const internals = (window as unknown as { __TAURI_INTERNALS__?: TauriCoreApi })
    .__TAURI_INTERNALS__;
  return internals?.invoke ?? null;
}

export async function pickAuthorizedFolderNative(): Promise<AuthorizedFolder | null> {
  const invoke = await getInvoke();
  if (!invoke) return null;
  const record = await invoke<
    | {
        id: string;
        path: string;
        label: string;
        read_only: boolean;
        granted_at: string;
      }
    | null
  >('pick_authorized_folder');
  if (!record) return null;
  return {
    ...record,
    indexed: false,
    file_count: null,
  };
}

export async function listNativeFolderEntries(
  folderPath: string,
): Promise<FileEntry[] | null> {
  const invoke = await getInvoke();
  if (!invoke) return null;
  return invoke<FileEntry[]>('list_folder_entries', { folderPath });
}

export async function revokeNativeFolder(folderPath: string): Promise<boolean> {
  const invoke = await getInvoke();
  if (!invoke) return false;
  return invoke<boolean>('revoke_authorized_folder', { folderPath });
}

export async function setNativeFolderAccess(
  folderPath: string,
  readOnly: boolean,
): Promise<AuthorizedFolder | null> {
  const invoke = await getInvoke();
  if (!invoke) return null;
  const record = await invoke<{
    id: string;
    path: string;
    label: string;
    read_only: boolean;
    granted_at: string;
  }>('set_folder_access', { folderPath, readOnly });
  return { ...record, indexed: false, file_count: null };
}

export async function openNativeAuthorizedFile(
  filePath: string,
): Promise<void> {
  const invoke = await getInvoke();
  if (!invoke) {
    throw new Error('Desktop Tauri shell is required to open local files.');
  }
  await invoke<void>('open_authorized_file', { filePath });
}

export async function getDesktopBackendStatus(): Promise<{
  listening: boolean;
  managed_pid: number | null;
  python_path: string | null;
  project_root: string | null;
  last_error: string | null;
} | null> {
  const invoke = await getInvoke();
  if (!invoke) return null;
  return invoke('get_backend_status');
}

export async function restartDesktopBackend(): Promise<{
  listening: boolean;
  managed_pid: number | null;
  python_path: string | null;
  project_root: string | null;
  last_error: string | null;
} | null> {
  const invoke = await getInvoke();
  if (!invoke) return null;
  return invoke('restart_backend');
}
