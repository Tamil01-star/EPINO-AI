# EPINO AI — Setup & Verification Guide

## 1. Prerequisites (Windows)
- **WebView2 Runtime:** Verified installed (`159.0.4402.72`)
- **Node.js 20+** (verified: `v20.13.1`) — Frontend (`frontend/`) & Desktop CLI (`desktop/`)
- **Rust (`rustup`) + Visual Studio C++ Build Tools (MSVC)** — Required to compile the Windows `.exe` / `.msi` installer (`desktop/src-tauri/`):
  ```powershell
  winget install Rustlang.Rustup
  winget install Microsoft.VisualStudio.2022.BuildTools --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
  ```
- **Python 3.11+ (`python` / `uv`)** — Required for the local FastAPI + UMICON 2.0 backend (`backend/`):
  ```powershell
  winget install Python.Python.3.12
  ```
- **UMICON 2.0 model files** placed inside `models/umicon-2.0/` (see `models/umicon-2.0/README.md`)
- **Media tools (Phase 5):** `ffmpeg` on `PATH` (`winget install Gyan.FFmpeg`), plus Tesseract OCR binary for OCR tasks

## 2. Run Each Layer
- **Frontend (Phase 1):**
  ```powershell
  cd frontend
  npm install
  npm run typecheck
  npm test
  npm run build
  ```
- **Backend (Phases 3–6):**
  ```powershell
  cd backend
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  uvicorn app.main:app --host 127.0.0.1 --port 8742
  ```
- **Desktop Tauri Shell & Windows Installer (Phase 2):**
  ```powershell
  cd desktop
  npm install
  npm run dev     # Launches native desktop window + frontend + supervised backend
  npm run build   # Builds Windows .exe / .msi installer in desktop/src-tauri/target/release/bundle/
  ```
  Run Rust unit tests:
  ```powershell
  cd desktop\src-tauri
  cargo test
  ```
- **Tests (Phase 7):**
  ```powershell
  cd backend
  pytest ../tests
  ```

## 3. Credential Storage (Never Commit Secrets)
Store optional API tokens in the Windows Credential Manager / OS secure keychain via Tauri's `store_secret` command or Python `keyring` under service `ai.epino.desktop`:
- `whatsapp_access_token`, `whatsapp_phone_number_id`
- `telegram_bot_token`
- `gmail_oauth_token`
- `ms_graph_oauth_token`
- Optional cloud: `neon_database_url`, `r2_access_key_id`, `r2_secret_access_key`
