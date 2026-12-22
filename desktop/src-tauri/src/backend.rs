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
    pub project_root: Option<String>,
    pub last_error: Option<String>,
}

#[derive(Default)]
pub struct BackendProcessState {
    child: Mutex<Option<Child>>,
    last_error: Mutex<Option<String>>,
    python_path: Mutex<Option<String>>,
    project_root: Mutex<Option<String>>,
}

impl BackendProcessState {
    pub fn is_port_open() -> bool {
        let addr: SocketAddr = "127.0.0.1:8742".parse().expect("valid loopback addr");
        TcpStream::connect_timeout(&addr, Duration::from_millis(250)).is_ok()
    }

    pub fn resolve_project_root() -> Option<PathBuf> {
        let mut search_roots = Vec::new();
        if let Ok(env_root) = std::env::var("EPINO_PROJECT_ROOT") {
            if !env_root.trim().is_empty() {
                search_roots.push(PathBuf::from(env_root));
            }
        }
        if let Ok(cwd) = std::env::current_dir() {
            search_roots.push(cwd);
        }
        if let Ok(exe) = std::env::current_exe() {
            if let Some(parent) = exe.parent() {
                search_roots.push(parent.to_path_buf());
            }
        }
        for base in search_roots {
            for ancestor in base.ancestors().take(6) {
                if ancestor.join("backend").join("app").join("main.py").exists() {
                    return std::fs::canonicalize(ancestor).ok();
                }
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
        let root_opt = Self::resolve_project_root();
        if let Some(ref root) = root_opt {
            if let Ok(mut r) = self.project_root.lock() {
                *r = Some(root.to_string_lossy().to_string());
            }
        }

        if Self::is_port_open() {
            return self.status();
        }

        // If a managed child is already booting, wait for it rather than spawning a duplicate.
        let already_alive = if let Ok(mut guard) = self.child.lock() {
            match guard.as_mut() {
                Some(child) => match child.try_wait() {
                    Ok(None) => true,
                    _ => {
                        *guard = None;
                        false
                    }
                },
                None => false,
            }
        } else {
            false
        };
        if already_alive {
            for _ in 0..24 {
                if Self::is_port_open() {
                    break;
                }
                std::thread::sleep(Duration::from_millis(250));
            }
            return self.status();
        }

        let Some(project_root) = root_opt else {
            let msg = "EPINO AI project root (backend/app/main.py) could not be located.".to_string();
            if let Ok(mut err) = self.last_error.lock() {
                *err = Some(msg);
            }
            return self.status();
        };

        let backend_dir = project_root.join("backend");
        let mut local_data_dir = project_root.join("local_data");
        if std::fs::create_dir_all(&local_data_dir).is_err() {
            if let Ok(exe) = std::env::current_exe() {
                if let Some(parent) = exe.parent() {
                    let alt = parent.join("local_data");
                    if std::fs::create_dir_all(&alt).is_ok() {
                        local_data_dir = alt;
                    }
                }
            }
        }
        let models_dir = project_root.join("models").join("unicon-2.0");
        let ollama_models_dir = project_root.join("models").join("ollama");
        let hf_dir = local_data_dir.join("cache").join("huggingface");
        let st_dir = local_data_dir.join("cache").join("sentence_transformers");
        let torch_dir = local_data_dir.join("cache").join("torch");
        let temp_dir = local_data_dir.join("temp");
        let logs_dir = local_data_dir.join("logs");
        for dir in [&local_data_dir, &ollama_models_dir, &hf_dir, &st_dir, &torch_dir, &temp_dir, &logs_dir] {
            let _ = std::fs::create_dir_all(dir);
        }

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

        let log_path = logs_dir.join("backend.log");
        let stdout_cfg = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(&log_path)
            .map(Stdio::from)
            .unwrap_or_else(|_| Stdio::null());
        let stderr_cfg = std::fs::OpenOptions::new()
            .create(true)
            .append(true)
            .open(&log_path)
            .map(Stdio::from)
            .unwrap_or_else(|_| Stdio::null());

        let mut cmd = Command::new(&python_bin);
        cmd.current_dir(&backend_dir)
            .env("EPINO_PROJECT_ROOT", &project_root)
            .env("EPINO_LOCAL_DATA_DIR", &local_data_dir)
            .env("EPINO_MODELS_DIR", &models_dir)
            .env("OLLAMA_MODELS", &ollama_models_dir)
            .env("HF_HOME", &hf_dir)
            .env("TRANSFORMERS_CACHE", &hf_dir)
            .env("SENTENCE_TRANSFORMERS_HOME", &st_dir)
            .env("TORCH_HOME", &torch_dir)
            .env("TMP", &temp_dir)
            .env("TEMP", &temp_dir)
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
            .stdout(stdout_cfg)
            .stderr(stderr_cfg);

        #[cfg(windows)]
        {
            const CREATE_NO_WINDOW: u32 = 0x0800_0000;
            cmd.creation_flags(CREATE_NO_WINDOW);
        }

        match cmd.spawn() {
            Ok(mut child) => {
                for _ in 0..24 {
                    if Self::is_port_open() {
                        break;
                    }
                    if let Ok(Some(_)) = child.try_wait() {
                        break;
                    }
                    std::thread::sleep(Duration::from_millis(250));
                }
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
        let project_root = self.project_root.lock().ok().and_then(|g| g.clone());
        let last_error = self.last_error.lock().ok().and_then(|g| g.clone());
        BackendRuntimeStatus {
            listening: Self::is_port_open(),
            managed_pid,
            python_path,
            project_root,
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
