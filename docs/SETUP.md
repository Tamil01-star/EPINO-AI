# EPINO AI — Setup & Verification Guide

## 1. Prerequisites (Windows)
- **Node.js 20+** (verified: `v20.13.1`) — Frontend (`frontend/`)
- **Rust (`rustup`) + Visual Studio C++ Build Tools + WebView2** — Desktop Shell (`desktop/src-tauri/`)
- **Python 3.11+ (`python` / `uv`)** — Backend (`backend/`)
- **UMICON 2.0 model files** placed inside `models/umicon-2.0/` (see `models/umicon-2.0/README.md`)
- **Media tools (Phase 5):** `ffmpeg` on `PATH`, plus Tesseract OCR binary for OCR tasks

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
- **Desktop Tauri Shell (Phase 2):**
  ```powershell
  cd desktop\src-tauri
  cargo test
  cargo tauri dev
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
