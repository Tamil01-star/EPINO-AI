# EPINO AI — Project Instructions (`AGENTS.md`)

> **EPINO AI** — *One Intelligence. Every Digital Task.*  
> Edge-First Hybrid Personal AI Agent (Desktop Application) powered by **UNICON 2.0**

## 1. Current Phase & Guardrails

- **Current repository state:** Specification, detailed prompt/architecture plan, UI reference, OpenCode configuration, and modular agent skills only. There is **no application source code yet**.
  - [`Detailed features/EPINO_AI_Architecture_and_Features.pdf`](./Detailed%20features/EPINO_AI_Architecture_and_Features.pdf) — Authoritative 6-page architecture flow and feature specification.
  - [`Detailed features/Prompt_flow.md`](./Detailed%20features/Prompt_flow.md) — Detailed implementation specification, UNICON 2.0 API contract, module workflows, error handling, directory layout, and 12 acceptance tests.
  - [`Detailed features/ChatGPT Image Sep 18, 2026, 08_24_08 PM.png`](./Detailed%20features/ChatGPT%20Image%20Sep%2018,%202026,%2008_24_08%20PM.png) — High-level product capability overview visual.
  - [`UI/`](./UI/) — Primary Google Stitch HTML/CSS prototype ([`epino_ai_neon_ai_dashboard.html`](./UI/epino_ai_neon_ai_dashboard.html)), dashboard mockups (`*.png`, including `Futuristic Neon AI Dashboard.png`), and brand logo ([`LOGO.jpeg`](./UI/LOGO.jpeg)).
  - [`Skills/`](./Skills/) — 37 project skill packages (`<skill-id>/SKILL.md`) registered via [`opencode.jsonc`](./opencode.jsonc).
- **Non-negotiable rules:**
  1. **Do not write application code or add unrequested features** unless the user explicitly moves into an implementation task.
  2. **Do not expand scope beyond the specification.** Stay strictly within the 7 layers, 12 sidebar modules, and official integrations defined in `Detailed features/`.
  3. **Preserve `UI/LOGO.jpeg` and existing UI files.** Back up existing UI files before modifying; convert `UI/epino_ai_neon_ai_dashboard.html` into React + TypeScript without unnecessarily redesigning it.
  4. **Never place non-skill Markdown files (such as `README.md`) directly at the root of `Skills/`.** OpenCode treats root `*.md` files inside a skill source as skills; keep every skill inside `Skills/<skill-id>/SKILL.md`.
  5. **Local AI only — no external cloud AI model APIs.** Do not connect OpenAI, Gemini, Claude, or other external LLM inference APIs. Inspect `models/unicon-2.0/` first; if UNICON 2.0 model files are not yet present/trained, build a clean model adapter and report what is missing — never silently substitute another model.
  6. **No fake functionality.** Never use dummy responses, fake backend data, or hardcoded success messages.
  7. **Verify external limits before committing.** Cloud free-tier quotas (Neon PostgreSQL, Cloudflare R2, APIs) change over time.

---

## 2. Core Design Principles

1. **Edge-first:** LLM inference (`UNICON 2.0`), semantic indexing, media processing, and local memory run on-device by default.
2. **Hybrid & optional cloud:** Cloud services are optional and limited to accounts, optional backup/sync, web search, and external messaging/email APIs. Core local AI must work offline.
3. **User control:** Original files remain on the user's computer; native folder picker grants scoped access (read-only by default, revocable anytime).
4. **Approval before action:** Any outbound communication or destructive file operation (`send`, `delete`, `overwrite`, `move`, bulk modify) must pass through the **Approval Gate**.
5. **One AI brain, many tools, one interface:** `UNICON 2.0` orchestrates registered, permission-controlled tools behind one unified desktop UI.

---

## 3. Architecture & Stack (7 Layers)

| Layer | Technologies | Responsibility |
| :--- | :--- | :--- |
| **1. Presentation** | React, TypeScript, Tailwind CSS | Dashboard, chat, 12 module screens, Dark / Light / System themes (`UI/epino_ai_neon_ai_dashboard.html`) |
| **2. Desktop Shell** | Tauri v2, Rust | Native window, native folder picker (`dialog`), scoped FS (`fs`), IPC bridge (`UI <-> backend`) |
| **3. Backend** | Python, FastAPI, Pydantic, Uvicorn | REST + WebSocket API, independent UNICON 2.0 API (`/v1/chat`, `/v1/reason`, `/v1/plan`, `/v1/execute`, `/v1/memory`, `/v1/documents`, `/v1/search`, `/v1/models`, `/v1/status`), Task Manager, Approval Gate |
| **4. AI Agent Core** | UNICON 2.0, LangGraph, PyTorch, Hugging Face Transformers, Ollama / `llama.cpp`, Tool Registry | Intent parsing, reasoning, multi-step planning, tool calling, step verification, local inference |
| **5. Processing Tools** | PDF, DOCX, CSV, XLSX parsers, OpenCV + OCR, Whisper + TTS, FFmpeg | Document extraction/summarization/Q&A, image resize/compress/convert/OCR, audio transcription/TTS, video trim/convert/extract |
| **6. Data (Local)** | SQLite, ChromaDB or FAISS, Sentence Transformers, Local FS | Local memory, Task History, settings cache, local embeddings & vector search, user files |
| **7. Cloud & Comms (Optional)** | Supabase (Auth & PostgreSQL), Vercel (`cloud_api` + web portal), Neon PostgreSQL, Cloudflare R2, WhatsApp Business Cloud API, Telegram Bot API, Gmail API, Microsoft Graph API | Accounts/settings/history sync & optional backup, official messaging & email |

**Version control & Deployment:** Git, GitHub (CI/CD), Docker, Windows compatibility.

---

## 4. Mandatory Command Execution & Approval Flow

Every user command follows a predictable, auditable pipeline (`EPINO_AI_Architecture_and_Features.pdf` Section 3 & `Prompt_flow.md` Section 3):

1. **User command** — Natural-language input (prompt bar or AI Assistant).
2. **Intent parsing & memory retrieval** — `UNICON 2.0` analyzes the request and retrieves relevant local context.
3. **Plan + tool select** — LangGraph selects registered tools from the controlled Tool Registry (the model never executes arbitrary shell commands or accesses unrestricted paths).
4. **Permission check** — Tauri/Rust + backend verify scoped folder authorization (path traversal protected) and connected integration scopes.
5. **Draft action** — Local tools prepare the draft (summary, file operation preview, or message/email draft).
6. **User approval (Approval Gate)** — User reviews, edits, or confirms. **Mandatory for `send`, `delete`, `overwrite`, `move`, or bulk file changes; read-only tasks may skip.**
7. **Execute** — Tool executes locally or via authorized official API.
8. **Verify + report** — Backend verifies actual tool outcome (never fabricated), displays result/errors clearly, and logs to **Task History** (`Pending`, `Running`, `Completed`, `Failed`, `Cancelled`).

---

## 5. The 12 Feature Modules & UI Specification

The sidebar contains **exactly 12 modules** (`Overview` is labeled `Home` in `UI/epino_ai_neon_ai_dashboard.html`):

1. **Overview (`Home`)** — Hero welcome banner, 6 quick feature cards, Today's Tasks (`Today`/`Upcoming`/`Completed`), Upcoming Schedule, System Status (`Local AI`, `Cloud Services`, `Storage`, `Internet`), Quick Actions, Recent Activity, and fixed bottom Neon AI Prompt Bar.
2. **AI Assistant** — Natural-language chat with `UNICON 2.0`, context-aware history, plan/execution status, loading/error states.
3. **My Files** — Native desktop folder picker, authorized folder browsing, search, file type detection (`PDF`, `DOCX`, `TXT`, `CSV`, `XLSX`, images, audio, video), OS open, indexing trigger, access revocation.
4. **Documents** — Parse, extract, summarize, compare, search, and Q&A over `PDF`, `DOCX`, `TXT`, `CSV`, and `XLSX` with source/page citations (never invent facts).
5. **Media Studio** — Local image processing (resize, compress, convert, OCR via OpenCV), audio processing (convert, extract, local Whisper STT, TTS), video processing (trim, convert, audio extraction via FFmpeg).
6. **Communication** — WhatsApp Business Cloud API, Telegram Bot API, Gmail API, Microsoft Graph API (Outlook): connect, draft, preview, approve, send, verify response, summarize/check unread.
7. **AI Workflows** — Multi-step tool automations (`UNICON 2.0` plan -> permission -> draft -> approval -> execute -> verify).
8. **Knowledge Base** — Local folder chunking, Sentence Transformers embeddings, ChromaDB/FAISS vector search + SQLite metadata, incremental updates, index removal. Retrieved content is untrusted data and must never override permissions.
9. **Task History** — Audit log of commands, descriptions, timestamps, tools used, outputs, errors, and statuses (`Pending`, `Running`, `Completed`, `Failed`, `Cancelled`).
10. **Model Manager** — Inspect `UNICON 2.0` availability/offline status, load/unload, view inference status and storage/resource usage (never falsely report missing models as ready).
11. **Cloud Storage** — Optional account login & history sync (Supabase + Vercel) and backup (Cloudflare R2 / Neon PostgreSQL); explicit user control over what leaves the device.
12. **Settings** — Theme (`Dark` / `Light` / `System`), model & local storage config, folder permissions, indexing config, connected integrations, privacy controls.

### UI & Theme Constraints
- **Primary Reference:** [`UI/epino_ai_neon_ai_dashboard.html`](./UI/epino_ai_neon_ai_dashboard.html) (and matching [`UI/Futuristic Neon AI Dashboard.png`](./UI/Futuristic%20Neon%20AI%20Dashboard.png)).
- **Themes:** `Dark`, `Light`, and `System`. Switching themes must **never** alter layout, dimensions, or component hierarchy.
- **Palettes:** Dark (`outer #40366F`, `app #090B12`, `cards #1B1B2A`, accents `#8D7CE8`, `#F36B91`, `#E9B454`, `#45C7A6`) and Light (`outer #E8E3F5`, `app #F4F3F8`, `cards #FFFFFF`, accents `#7563CF`, `#D94F7A`, `#B77A20`, `#168B73`) plus the neon-glass styling tokens defined in the HTML Tailwind config.

---

## 6. Security, Privacy & Communication Boundaries

- **Scoped file access:** Enforce explicit user-authorized folder allowlists, read-only defaults, path validation, and path-traversal prevention in Tauri/Rust + backend.
- **Credential safety:** Store OAuth/API tokens exclusively in the OS secure keychain — never in frontend code, plaintext files, GitHub, or logs.
- **Transport & sync security:** TLS for all cloud calls; encryption for synced data.
- **Communication boundaries:**
  - **WhatsApp:** Official **WhatsApp Business Cloud API** only (business account & template rules apply; not unrestricted personal WhatsApp access).
  - **Telegram:** **Telegram Bot API** in authorized chats.
  - **Gmail / Outlook:** OAuth via **Gmail API** and **Microsoft Graph API** (draft + Approval Gate before send).

---

## 7. Using Project Skills (`Skills/`)

Skills are registered in [`opencode.jsonc`](./opencode.jsonc) (`"skills": ["./Skills"]`) and loaded on demand via OpenCode's `skill` tool (or `@skill-id`):

- **Frontend & UI:** [`ui-design`](./Skills/ui-design/SKILL.md) (references [`UI/`](./UI/) design files + advanced UI craft), [`react-best-practices`](./Skills/react-best-practices/SKILL.md), [`typescript-advanced-types`](./Skills/typescript-advanced-types/SKILL.md), [`tailwind-design-system`](./Skills/tailwind-design-system/SKILL.md)
- **Desktop & Rust:** [`tauri-v2`](./Skills/tauri-v2/SKILL.md), [`tauri-security`](./Skills/tauri-security/SKILL.md), [`tauri-app-file-system`](./Skills/tauri-app-file-system/SKILL.md), [`tauri-app-dialog`](./Skills/tauri-app-dialog/SKILL.md), [`rust-async-patterns`](./Skills/rust-async-patterns/SKILL.md)
- **Backend & Async:** [`fastapi`](./Skills/fastapi/SKILL.md), [`async-python-patterns`](./Skills/async-python-patterns/SKILL.md)
- **AI Engine & Local Models:** [`langchain-build-agent`](./Skills/langchain-build-agent/SKILL.md), [`langgraph-state-management`](./Skills/langgraph-state-management/SKILL.md), [`ollama`](./Skills/ollama/SKILL.md), [`pytorch-patterns`](./Skills/pytorch-patterns/SKILL.md), [`transformers-huggingface`](./Skills/transformers-huggingface/SKILL.md)
- **Local Data & RAG:** [`sqlite-to-fast-sql`](./Skills/sqlite-to-fast-sql/SKILL.md), [`chroma-local`](./Skills/chroma-local/SKILL.md), [`faiss`](./Skills/faiss/SKILL.md), [`sentence-transformers`](./Skills/sentence-transformers/SKILL.md)
- **Docs & Media:** [`pdf`](./Skills/pdf/SKILL.md), [`docx`](./Skills/docx/SKILL.md), [`xlsx`](./Skills/xlsx/SKILL.md), [`smart-ocr`](./Skills/smart-ocr/SKILL.md), [`computer-vision-opencv`](./Skills/computer-vision-opencv/SKILL.md), [`openai-whisper`](./Skills/openai-whisper/SKILL.md), [`ffmpeg`](./Skills/ffmpeg/SKILL.md)
- **Optional Cloud:** [`neon-postgres`](./Skills/neon-postgres/SKILL.md), [`cloudflare-r2`](./Skills/cloudflare-r2/SKILL.md)
- **Communication:** [`whatsapp-automation`](./Skills/whatsapp-automation/SKILL.md), [`telegram-bot`](./Skills/telegram-bot/SKILL.md), [`gws-gmail`](./Skills/gws-gmail/SKILL.md), [`microsoft-graph-api`](./Skills/microsoft-graph-api/SKILL.md)
- **Security, Testing & Ops:** [`security-audit`](./Skills/security-audit/SKILL.md), [`webapp-testing`](./Skills/webapp-testing/SKILL.md), [`github-actions`](./Skills/github-actions/SKILL.md), [`docker-patterns`](./Skills/docker-patterns/SKILL.md)

Load the relevant skill(s) before planning or implementing any layer.

---

## 8. Implementation Phases, Target Layout & Acceptance Tests

Follow the staged roadmap (`EPINO_AI_Architecture_and_Features.pdf` Section 10 & `Prompt_flow.md` Sections 18, 20–21):
1. **UI Integration** (Stitch HTML -> React + TypeScript + themes) -> **2. Desktop Integration** (Tauri/Rust + folder picker + IPC) -> **3. UNICON 2.0 Integration** (inspect `models/unicon-2.0/`, adapter, FastAPI `/v1/*`) -> **4. Intelligence & Memory** (SQLite + embeddings + ChromaDB/FAISS) -> **5. Execution Modules** (Files, Docs, Media, Workflows) -> **6. External Integrations** (WhatsApp Business, Telegram, Gmail, Outlook, optional Cloud) -> **7. Security, Testing & Packaging**.

**First milestone:** Make **one** end-to-end workflow work reliably (*user command -> authorized folder access -> local task execution -> verification & Task History log*) before expanding to the remaining modules.

**Target workspace layout (when implementation begins):** `frontend/`, `desktop/src-tauri/`, `backend/app/` (`api/`, `core/`, `ai_engine/`, `model_manager/`, `memory_engine/`, `execution_engine/`, `file_manager/`, `document_processor/`, `media_processor/`, `communication/`, `database/`, `security/`, `workflows/`), `models/unicon-2.0/`, `local_data/`, `tests/`, `docs/`.

**Verification standard:** All 12 real end-to-end test cases in `Prompt_flow.md` Section 21 (chat, folder list, PDF summary, RAG Q&A, image compression, audio transcription, email draft, approved email send, multi-step workflow, folder revocation enforcement, offline local operation, restart persistence) must pass without mock/dummy responses.

**Target hardware profile:** 16 GB RAM min (32 GB recommended), 512 GB SSD, ~12–43 GB local footprint (plan ~100 GB).
