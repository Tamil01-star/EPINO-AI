use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::sync::Mutex;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AuthorizedFolderRecord {
    pub id: String,
    pub path: String,
    pub label: String,
    pub read_only: bool,
    pub granted_at: String,
}

#[derive(Default)]
pub struct AllowlistState {
    folders: Mutex<HashMap<String, AuthorizedFolderRecord>>,
}

impl AllowlistState {
    /// Authorizes a directory after canonicalizing its path on disk.
    pub fn authorize(&self, raw_path: &str, read_only: bool) -> Result<AuthorizedFolderRecord, String> {
        let canonical = std::fs::canonicalize(raw_path)
            .map_err(|e| format!("FILE_ACCESS_DENIED: invalid folder '{raw_path}': {e}"))?;
        if !canonical.is_dir() {
            return Err("FILE_ACCESS_DENIED: selected path is not a directory".to_string());
        }
        let path_str = canonical.to_string_lossy().to_string();
        let label = canonical
            .file_name()
            .map(|s| s.to_string_lossy().to_string())
            .unwrap_or_else(|| path_str.clone());
        let record = AuthorizedFolderRecord {
            id: path_str.clone(),
            path: path_str.clone(),
            label,
            read_only,
            granted_at: chrono::Utc::now().to_rfc3339(),
        };
        let mut guard = self
            .folders
            .lock()
            .map_err(|_| "Internal lock error".to_string())?;
        guard.insert(path_str, record.clone());
        Ok(record)
    }

    /// Revokes access for an authorized folder immediately.
    pub fn revoke(&self, raw_path: &str) -> Result<bool, String> {
        let mut guard = self
            .folders
            .lock()
            .map_err(|_| "Internal lock error".to_string())?;
        if guard.remove(raw_path).is_some() {
            return Ok(true);
        }
        if let Ok(canonical) = std::fs::canonicalize(raw_path) {
            let key = canonical.to_string_lossy().to_string();
            return Ok(guard.remove(&key).is_some());
        }
        Ok(false)
    }

    pub fn list(&self) -> Result<Vec<AuthorizedFolderRecord>, String> {
        let guard = self
            .folders
            .lock()
            .map_err(|_| "Internal lock error".to_string())?;
        Ok(guard.values().cloned().collect())
    }

    /// Validates that `target` resolves inside an authorized folder and never escapes via symlinks or `..`.
    pub fn validate_path(&self, target: &str, require_write: bool) -> Result<PathBuf, String> {
        let candidate = Path::new(target);
        if candidate
            .components()
            .any(|c| matches!(c, std::path::Component::ParentDir))
        {
            return Err("FILE_ACCESS_DENIED: path traversal ('..') is forbidden".to_string());
        }
        let canonical = std::fs::canonicalize(candidate)
            .map_err(|e| format!("FILE_ACCESS_DENIED: cannot resolve '{target}': {e}"))?;

        let guard = self
            .folders
            .lock()
            .map_err(|_| "Internal lock error".to_string())?;

        for record in guard.values() {
            let root = PathBuf::from(&record.path);
            if canonical.starts_with(&root) {
                if require_write && record.read_only {
                    return Err("FILE_ACCESS_DENIED: folder is mounted read-only".to_string());
                }
                return Ok(canonical);
            }
        }
        Err("FOLDER_PERMISSION_REVOKED: path is outside authorized folders".to_string())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn blocks_traversal_and_unapproved_paths() {
        let state = AllowlistState::default();
        let temp_dir = std::env::temp_dir().join("epino_perm_test");
        let _ = std::fs::create_dir_all(&temp_dir);
        let child = temp_dir.join("doc.txt");
        std::fs::write(&child, "hello").unwrap();

        state
            .authorize(&temp_dir.to_string_lossy(), true)
            .expect("authorize temp dir");

        assert!(state.validate_path(&child.to_string_lossy(), false).is_ok());
        assert!(state.validate_path(&child.to_string_lossy(), true).is_err());
        assert!(state.validate_path("../secret.txt", false).is_err());

        state
            .revoke(&temp_dir.to_string_lossy())
            .expect("revoke temp dir");
        assert!(state.validate_path(&child.to_string_lossy(), false).is_err());

        let _ = std::fs::remove_dir_all(&temp_dir);
    }
}
