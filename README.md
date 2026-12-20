# EPINO AI

> **One Intelligence. Every Digital Task.**  
> Edge-First Hybrid Personal AI Agent (Desktop Application) powered by **UNICON 2.0**

![EPINO AI Dashboard](./UI/Futuristic%20Neon%20AI%20Dashboard.png)

EPINO AI is a local-first desktop workspace that brings document analysis, scoped file management, local media processing, semantic search, multi-step workflows, and approval-gated communication into one unified interface powered by **UNICON 2.0**.

---

## Core Design Principles

- **Edge-First Local AI:** Inference (`UNICON 2.0`), semantic indexing, OCR, audio/video processing, and local memory run on your device by default — **no external cloud LLM APIs** (OpenAI, Gemini, Claude, etc.) are connected.
- **Truthful Model Status:** EPINO AI inspects `models/unicon-2.0/` directly and reports exact readiness or missing artifacts — never faking model responses or silently substituting another model.
- **User-Controlled File Access:** Original files stay on your machine. Access is granted explicitly via folder allowlists (read-only by default, path-traversal protected, and revocable anytime).
- **Mandatory Approval Gate (Step 6):** Outbound communications (`send`) and destructive file actions (`delete`, `overwrite`, `move`, bulk modify) always pause for user review, editing, and explicit confirmation before execution.
- **Self-Contained Program Data:** Databases, vector indexes, ML caches, logs, temp files, and WebView2 profile state stay inside the project's `local_data/` directory.
- **Theme Parity:** Full **Dark**, **Light**, and **System** theme support without altering layout or component hierarchy.

---

## Architecture (7 Layers)

| Layer | Technologies | Responsibility |
| :--- | :--- | :--- |
| **1. Presentation** | React 19, TypeScript, Tailwind CSS v4, Vite | Neon dashboard, bottom **UNICON 2.0** prompt bar, and 12 module screens |
| **2. Desktop Shell** | Tauri v2, Rust | Native window, native folder picker, scoped FS, backend process supervisor, OS keychain bridge |
| **3. Backend API** | Python 3.11+, FastAPI, Pydantic, Uvicorn | `/v1/*` REST & WebSocket API (`/v1/status`, `/v1/models`, `/v1/chat`, `/v1/execute`, `/v1/documents`, `/v1/search`, etc.) |
| **4. AI Agent Core** | UNICON 2.0, LangGraph, PyTorch, Transformers, Ollama / `llama.cpp` | Intent parsing, local planning, controlled tool selection, verification |
| **5. Processing Tools** | PyMuPDF, `python-docx`, `openpyxl`, OpenCV + OCR, `faster-whisper`, `pyttsx3`, FFmpeg | Document parsing/Q&A, image resize/compress/OCR, audio STT/TTS, video trim/convert |
| **6. Local Data** | SQLite, ChromaDB / FAISS, Sentence Transformers | Task history, conversation memory, folder permissions, local vector search (`local_data/`) |
| **7. Optional Cloud & Comms** | Neon PostgreSQL, Cloudflare R2, WhatsApp Business Cloud API, Telegram Bot API, Gmail API, Microsoft Graph API | Optional encrypted backup and official approval-gated messaging/email |

---

## The 12 Sidebar Modules

1. **Home (`Overview`)** — Welcome banner, 6 module cards, Today's Tasks, Upcoming Schedule, live System Status, Quick Actions, Recent Activity, and the **UNICON 2.0** prompt bar.
2. **AI Assistant** — Natural-language chat, plan steps, and local tool orchestration with **UNICON 2.0**.
3. **My Files** — Scoped folder authorization, browsing, file-type detection, search, OS open, and instant revocation.
4. **Documents** — Extract, summarize, compare, and Q&A over `PDF`, `DOCX`, `TXT`, `CSV`, and `XLSX` with source/page citations.
5. **Media Studio** — Local image processing & OCR (OpenCV), audio transcription/TTS (Whisper), and video conversion/extraction (FFmpeg).
6. **Communication** — Official **Gmail**, **Outlook (Microsoft Graph)**, **Telegram Bot**, and **WhatsApp Business Cloud** integrations with Approval Gate review before sending.
7. **AI Workflows** — Multi-step pipelines (e.g., summarize authorized docs -> draft message -> Approval Gate).
8. **Knowledge Base** — Local chunking, embeddings, ChromaDB/FAISS semantic search, and prompt-injection isolation (`<untrusted_data>`).
9. **Task History** — Persistent SQLite audit log (`Pending`, `Running`, `AwaitingApproval`, `Completed`, `Failed`, `Cancelled`).
10. **Model Manager** — Inspect `models/unicon-2.0/`, load/unload **UNICON 2.0**, and view offline availability.
11. **Cloud Storage** — Strictly optional backup/sync status (`Cloudflare R2` / `Neon PostgreSQL`).
12. **Settings** — Theme (`Dark` / `Light` / `System`), storage paths, folder permissions, indexing, and log redaction controls.

---

## Repository Layout

```text
EPINO AI/
├── frontend/              # React + TypeScript + Tailwind desktop UI
├── desktop/               # Tauri v2 + Rust native desktop shell
├── backend/               # FastAPI + LangGraph + UNICON 2.0 adapter & local tools
├── models/unicon-2.0/     # Place local UNICON 2.0 weights/config or Modelfile here
├── local_data/            # Local SQLite DB, ChromaDB/FAISS indexes, caches, WebView2 profile (gitignored)
├── tests/                 # API contract, security/permission, and E2E acceptance tests
├── docs/                  # Setup & verification guide (docs/SETUP.md)
├── Detailed features/     # Architecture PDF & prompt flow specifications
├── UI/                    # Original HTML/CSS design reference & brand assets
├── Skills/                # 37 modular OpenCode skill definitions
├── AGENTS.md              # Project rules & architectural guardrails
└── opencode.jsonc         # OpenCode configuration
```

---

## Quick Start (Windows)

### 1. Prerequisites
- **Python 3.11+** (tested with Python 3.12)
- **Node.js 20+**
- **Rust (`rustup`)** + **Visual Studio 2022 Build Tools** (*MSVC v143 C++ x64/x86 build tools* + *Windows 11/10 SDK*) — required only for compiling the Tauri desktop `.exe` / `.msi`
- **Optional:** `ffmpeg` on `PATH` (for video/audio media tasks) and **UNICON 2.0** model files inside `models/unicon-2.0/` (see [`models/unicon-2.0/README.md`](./models/unicon-2.0/README.md))

### 2. Clone the Repository
```powershell
git clone https://github.com/Tamil01-star/EPINO-AI.git
cd EPINO-AI
```

### 3. Start the Local Backend (`127.0.0.1:8742`)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8742
```

### 4. Start the Web UI (`http://localhost:1420`)
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```

### 5. Launch or Build the Native Desktop App (Tauri)
Once Rust and Visual Studio C++ Build Tools are installed (ensure ports `1420` and `8742` are free before `npm run dev`):
```powershell
cd desktop
npm install
npm run dev     # Launch native desktop window
npm run build   # Build Windows .exe / .msi installer in desktop/src-tauri/target/release/bundle/
```

For full setup, credential keychain storage (`ai.epino.desktop`), and verification details, see [`docs/SETUP.md`](./docs/SETUP.md).

---

## Verification

```powershell
# Backend security, API contract, and acceptance tests
cd backend
.\.venv\Scripts\python.exe -m pytest -v ../tests

# Frontend typecheck, unit tests, and production bundle
cd ..\frontend
npm run typecheck
npm test
npm run build
```
