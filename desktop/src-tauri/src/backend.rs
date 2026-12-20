use serde::Serialize;
use std::net::{SocketAddr, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::Duration;
use tauri::State;

#[cfg(windows)]
use std::os::windows::process::CommandExt;

#[derive(Debug, Clone, Serialize)]
pub struct BackendRuntimeStatus {
    pub listening: bool,
    pub managed_pid: Option<u32>,
    pub python_path: Option<String>,
    pub last_error: Option<String>,
}

#[derive(Default)]
pub struct BackendProcessState {
    child: Mutex<Option<Child>>,
    last_error: Mutex<Option<String>>,
    python_path: Mutex<Option<String>>,
}

impl BackendProcessState {
    pub fn is_port_open() -> bool {
        let addr: SocketAddr = "127.0.0.1:8742".parse().expect("valid loopback addr");
        TcpStream::connect_timeout(&addr, Duration::from_millis(250)).is_ok()
    }

    fn resolve_backend_dir() -> Option<PathBuf> {
        let cwd = std::env::current_dir().ok()?;
        let candidates = [
            cwd.join("backend"),
            cwd.join("..").join("backend"),
            cwd.join("..").join("..").join("backend"),
        ];
        for cand in candidates {
            if cand.join("app").join("main.py").exists() {
                return std::fs::canonicalize(cand).ok();
            }
        }
        None
    }

    fn resolve_python_bin(backend_dir: &Path) -> Option<String> {
        let venv_win = backend_dir.join(".venv").join("Scripts").join("python.exe");
        if venv_win.exists() {
            return Some(venv_win.to_string_lossy().to_string());
        }
        let venv_unix = backend_dir.join(".venv").join("bin").join("python");
        if venv_unix.exists() {
            return Some(venv_unix.to_string_lossy().to_string());
        }
        Some("python".to_string())
    }

    pub fn ensure_started(&self) -> BackendRuntimeStatus {
        if Self::is_port_open() {
            return self.status();
        }

        let Some(backend_dir) = Self::resolve_backend_dir() else {
            let msg = "Backend directory (backend/app/main.py) could not be located.".to_string();
            if let Ok(mut err) = self.last_error.lock() {
                *err = Some(msg);
            }
            return self.status();
        };

        let Some(python_bin) = Self::resolve_python_bin(&backend_dir) else {
            let msg = "Python 3.11+ interpreter not found for EPINO AI backend.".to_string();
            if let Ok(mut err) = self.last_error.lock() {
                *err = Some(msg);
            }
            return self.status();
        };

        if let Ok(mut p) = self.python_path.lock() {
            *p = Some(python_bin.clone());
        }

        let mut cmd = Command::new(&python_bin);
        cmd.current_dir(&backend_dir)
            .args([
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                "8742",
            ])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null());

        #[cfg(windows)]
        {
            const CREATE_NO_WINDOW: u32 = 0x0800_0000;
            cmd.creation_flags(CREATE_NO_WINDOW);
        }

        match cmd.spawn() {
            Ok(child) => {
                if let Ok(mut guard) = self.child.lock() {
                    *guard = Some(child);
                }
                if let Ok(mut err) = self.last_error.lock() {
                    *err = None;
                }
            }
            Err(e) => {
                if let Ok(mut err) = self.last_error.lock() {
                    *err = Some(format!(
                        "Failed to start local FastAPI backend via '{python_bin}': {e}"
                    ));
                }
            }
        }

        self.status()
    }

    pub fn stop(&self) {
        if let Ok(mut guard) = self.child.lock() {
            if let Some(mut child) = guard.take() {
                let _ = child.kill();
                let _ = child.wait();
            }
        }
    }

    pub fn status(&self) -> BackendRuntimeStatus {
        let managed_pid = self
            .child
            .lock()
            .ok()
            .and_then(|g| g.as_ref().map(|c| c.id()));
        let python_path = self.python_path.lock().ok().and_then(|g| g.clone());
        let last_error = self.last_error.lock().ok().and_then(|g| g.clone());
        BackendRuntimeStatus {
            listening: Self::is_port_open(),
            managed_pid,
            python_path,
            last_error,
        }
    }
}

#[tauri::command]
pub async fn get_backend_status(
    state: State<'_, BackendProcessState>,
) -> Result<BackendRuntimeStatus, String> {
    Ok(state.status())
}

#[tauri::command]
pub async fn restart_backend(
    state: State<'_, BackendProcessState>,
) -> Result<BackendRuntimeStatus, String> {
    state.stop();
    Ok(state.ensure_started())
}
