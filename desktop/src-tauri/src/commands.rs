use crate::keychain::{delete_keychain_secret, has_keychain_secret, set_keychain_secret};
use crate::permissions::{AllowlistState, AuthorizedFolderRecord};
use serde::Serialize;
use tauri::{AppHandle, State};
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_opener::OpenerExt;

#[derive(Debug, Serialize)]
pub struct LocalFileEntry {
    pub name: String,
    pub path: String,
    pub is_dir: bool,
    pub file_type: String,
    pub size_bytes: u64,
    pub modified_at: String,
}

fn classify_file_type(path: &std::path::Path, is_dir: bool) -> String {
    if is_dir {
        return "DIR".to_string();
    }
    match path
        .extension()
        .and_then(|e| e.to_str())
        .map(|s| s.to_ascii_lowercase())
        .as_deref()
    {
        Some("pdf") => "PDF".to_string(),
        Some("docx") => "DOCX".to_string(),
        Some("txt") | Some("md") => "TXT".to_string(),
        Some("csv") => "CSV".to_string(),
        Some("xlsx") => "XLSX".to_string(),
        Some("png" | "jpg" | "jpeg" | "webp" | "bmp") => "IMAGE".to_string(),
        Some("mp3" | "wav" | "flac" | "m4a" | "ogg") => "AUDIO".to_string(),
        Some("mp4" | "mov" | "mkv" | "avi" | "webm") => "VIDEO".to_string(),
        _ => "OTHER".to_string(),
    }
}

#[tauri::command]
pub async fn pick_authorized_folder(
    app: AppHandle,
    state: State<'_, AllowlistState>,
) -> Result<Option<AuthorizedFolderRecord>, String> {
    let selected = app.dialog().file().blocking_pick_folder();
    match selected {
        Some(file_path) => {
            let path_buf = file_path
                .into_path()
                .map_err(|e| format!("Invalid folder path: {e}"))?;
            let record = state.authorize(&path_buf.to_string_lossy(), true)?;
            Ok(Some(record))
        }
        None => Ok(None),
    }
}

#[tauri::command]
pub async fn list_authorized_folders(
    state: State<'_, AllowlistState>,
) -> Result<Vec<AuthorizedFolderRecord>, String> {
    state.list()
}

#[tauri::command]
pub async fn revoke_authorized_folder(
    folder_path: String,
    state: State<'_, AllowlistState>,
) -> Result<bool, String> {
    state.revoke(&folder_path)
}

#[tauri::command]
pub async fn set_folder_access(
    folder_path: String,
    read_only: bool,
    state: State<'_, AllowlistState>,
) -> Result<AuthorizedFolderRecord, String> {
    state.authorize(&folder_path, read_only)
}

#[tauri::command]
pub async fn list_folder_entries(
    folder_path: String,
    state: State<'_, AllowlistState>,
) -> Result<Vec<LocalFileEntry>, String> {
    let canonical = state.validate_path(&folder_path, false)?;
    let mut entries = Vec::new();
    let read_dir = std::fs::read_dir(&canonical)
        .map_err(|e| format!("FILE_ACCESS_DENIED: unable to read directory: {e}"))?;

    for item in read_dir.flatten() {
        let p = item.path();
        let meta = match item.metadata() {
            Ok(m) => m,
            Err(_) => continue,
        };
        let is_dir = meta.is_dir();
        let modified_at = meta
            .modified()
            .ok()
            .map(|t| chrono::DateTime::<chrono::Utc>::from(t).to_rfc3339())
            .unwrap_or_default();
        entries.push(LocalFileEntry {
            name: item.file_name().to_string_lossy().to_string(),
            path: p.to_string_lossy().to_string(),
            is_dir,
            file_type: classify_file_type(&p, is_dir),
            size_bytes: if is_dir { 0 } else { meta.len() },
            modified_at,
        });
    }
    Ok(entries)
}

#[tauri::command]
pub async fn open_authorized_file(
    app: AppHandle,
    file_path: String,
    state: State<'_, AllowlistState>,
) -> Result<(), String> {
    let canonical = state.validate_path(&file_path, false)?;
    app.opener()
        .open_path(canonical.to_string_lossy().to_string(), None::<&str>)
        .map_err(|e| format!("Failed to open file in OS: {e}"))
}

#[tauri::command]
pub async fn store_secret(key: String, value: String) -> Result<(), String> {
    set_keychain_secret(&key, &value)
}

#[tauri::command]
pub async fn has_secret(key: String) -> Result<bool, String> {
    has_keychain_secret(&key)
}

#[tauri::command]
pub async fn delete_secret(key: String) -> Result<(), String> {
    delete_keychain_secret(&key)
}
