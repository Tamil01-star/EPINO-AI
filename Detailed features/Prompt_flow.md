





# PROJECT: EPINO AI
## Complete Desktop AI Assistant Powered by UNICON 2.0

Act as a senior AI engineer, full-stack developer, desktop application architect, machine learning engineer, cybersecurity engineer and UI/UX developer.

Your responsibility is to develop a complete, functional, modular desktop AI application named **EPINO AI**, powered by my own AI model named **UNICON 2.0**.

This is not just a UI demonstration or frontend prototype. Build a real, functional application with a properly integrated AI engine, backend, local file access, memory system, document processing, media processing and supported communication integrations.

Follow every requirement below carefully.

IMPORTANT:
I have already created the UI design in an HTML file.

Before developing anything:

1. Inspect the existing project directory.
2. Find and examine my existing HTML, CSS and JavaScript files.
3. Understand the existing UI layout, components, colors, spacing, shadows, typography, navigation and design structure.
4. Preserve the existing logo.
5. Preserve the existing visual identity and layout.
6. Convert the existing HTML design into a functional application.
7. Do not unnecessarily redesign the interface.
8. Do not introduce additional features or dashboard sections that are not specified in this document.
9. If a feature already has a UI component, connect that component to its actual backend functionality.

The existing HTML design is the primary UI reference.

---

# 1. PRODUCT DEFINITION

Product Name: EPINO AI

AI Model Name: UNICON 2.0

Product Type: Desktop-first, local-first personal AI assistant.

Primary Objective:

Develop an intelligent desktop assistant that allows users to communicate with AI using natural-language commands and perform useful operations on their computers through explicitly authorized tools.

UNICON 2.0 acts as the intelligence engine.

EPINO AI acts as the desktop application through which users interact with UNICON 2.0.

The application must follow this architecture:

USER
 |
 v
EPINO AI DESKTOP APPLICATION
 |
 v
UNICON 2.0 API
 |
 v
AI INTELLIGENCE ENGINE
 |
 |---- Reasoning
 |---- Intent Recognition
 |---- Task Planning
 |---- Tool Selection
 |---- Memory Retrieval
 |
 v
EXECUTION ENGINE
 |
 |---- File Management
 |---- Document Processing
 |---- Media Processing
 |---- Communication Integrations
 |---- Local Automation
 |
 v
RESULT VERIFICATION
 |
 v
DISPLAY RESULT TO USER

Core principle:

ONE AI BRAIN → SPECIALIZED TOOLS → USER APPROVAL WHEN REQUIRED → VERIFIED RESULT.

---

# 2. TECHNOLOGY STACK

Use the following technology stack.

## Frontend

- React
- TypeScript
- Tailwind CSS
- Existing HTML/CSS design as the primary reference

## Desktop Application

- Tauri
- Rust
- Native desktop file and folder selection
- Secure communication between frontend and backend

## Backend

- Python
- FastAPI
- Pydantic
- Uvicorn
- REST API

## AI Engine

- UNICON 2.0
- Local model inference
- PyTorch where required
- Hugging Face Transformers where compatible
- Ollama or llama.cpp as an inference runtime if compatible with the actual model format

IMPORTANT:

Do not assume UNICON 2.0 is already a trained model or that it supports a particular inference interface.

First inspect the available model files, documentation, architecture and inference requirements.

If the model is not yet trained or available, implement a clean model adapter and report exactly what is missing.

Do not silently replace UNICON 2.0 with another AI model.

Do not connect OpenAI, Gemini, Claude or other external cloud AI model APIs.

The application must support local AI inference without depending on external cloud AI model APIs.

## Database and Memory

- SQLite for local application data.
- ChromaDB or FAISS for vector search, depending on compatibility.
- Sentence Transformers or a compatible local embedding model.
- Local storage for conversation history and knowledge indexing.

## Media Processing

- FFmpeg
- OpenCV
- Compatible local speech-to-text models when required.

## Development and Deployment

- Git
- GitHub
- Docker
- Windows compatibility

Use additional libraries only when necessary for the specified functionality.

---

# 3. UNICON 2.0 – AI INTELLIGENCE ENGINE

UNICON 2.0 is the central intelligence component of EPINO AI.

It must be designed as an independent, modular AI engine.

Its responsibilities:

1. Understand user instructions.
2. Recognize user intent.
3. Interpret natural-language commands.
4. Generate responses.
5. Break complicated instructions into smaller tasks.
6. Plan the execution sequence.
7. Identify the tools required.
8. Retrieve relevant information from local memory.
9. Request permission before sensitive operations.
10. Execute approved tool operations.
11. Verify execution results.
12. Report success, failure or partial completion.

## AI Processing Workflow

User sends a command.

UNICON 2.0:

STEP 1: Receive the user's message.

STEP 2: Analyze the message.

STEP 3: Identify the user's intention.

STEP 4: Determine whether the request needs:
- Normal AI response.
- Local knowledge retrieval.
- Document processing.
- File operations.
- Media processing.
- Communication integration.
- Multi-step automation.

STEP 5: Create an execution plan.

STEP 6: Select the required tool.

STEP 7: Check permissions.

STEP 8: Request user approval if required.

STEP 9: Execute the operation.

STEP 10: Verify the result.

STEP 11: Return the result to EPINO AI.

Do not allow the language model to execute arbitrary operating-system commands or access unrestricted files.

All operations must go through registered and permission-controlled tools.

---

# 4. UNICON/UNICON API DEVELOPMENT

Create an independent API for UNICON 2.0.

Use Python FastAPI.

Proposed API endpoints:

POST /v1/chat
POST /v1/reason
POST /v1/plan
POST /v1/execute
POST /v1/memory
POST /v1/documents
POST /v1/search

GET /v1/models
GET /v1/status

These are development requirements, not pre-existing endpoints.

## API responsibilities

- Accept user messages.
- Communicate with the local UNICON 2.0 model.
- Process AI responses.
- Handle task plans.
- Connect with the memory engine.
- Connect with registered execution tools.
- Return structured responses.
- Handle errors.
- Maintain conversation context.

Example request:

{
  "model": "unicon-2.0",
  "message": "Find all PDF files in my project folder",
  "mode": "local"
}

Example response:

{
  "model": "unicon-2.0",
  "status": "success",
  "message": "I found the PDF files in the selected folder.",
  "execution_required": true
}

Implement proper request validation and error handling.

Do not expose internal model files or private user information through unauthenticated endpoints.

---

# 5. EPINO AI DASHBOARD

Use my existing HTML dashboard design.

Do not create a different dashboard design.

Connect the existing dashboard components to real backend functionality.

The dashboard should display only the existing product information and the specified features.

Maintain the existing:

- Logo
- Sidebar structure
- Navigation
- Cards
- Shadows
- Colors
- Typography
- Spacing
- Layout
- Icons where already provided

The dashboard must support Dark Mode, Light Mode and System Mode.

Do not create separate layouts for light and dark themes.

Maintain the same component hierarchy and change only the theme styles.

Use the existing color palette from my UI reference wherever applicable.

---

# 6. AI ASSISTANT MODULE

Develop a functional AI chat interface powered by UNICON 2.0.

Required functionality:

- Natural-language conversation.
- User message input.
- AI response display.
- Conversation history.
- Context-aware conversations.
- Multi-step task planning.
- Tool selection.
- Execution status.
- Error reporting.
- Response loading indicators.
- Clear conversation functionality.

The assistant should understand commands related to the application's supported modules.

Example commands:

"Summarize the files in my project folder."

"Find a particular document."

"Analyze this spreadsheet."

"Convert this image into another format."

"Transcribe this audio file."

"Draft an email."

"Search my local knowledge base."

The assistant must not claim that an operation is completed unless the relevant tool confirms success.

---

# 7. MY FILES MODULE

Purpose:

Allow users to give EPINO AI access to selected folders on their computers.

IMPORTANT:

Users should not need to upload every file manually.

Use the native desktop folder picker to let users select the folders they want EPINO AI to access.

## Required functionality

1. Select a local folder.
2. Grant folder access.
3. Display authorized folders.
4. Browse authorized folders.
5. Search files.
6. Identify file types.
7. Read supported files.
8. Retrieve file information.
9. Open supported files through the operating system.
10. Index approved folders for knowledge retrieval.
11. Display indexing status.
12. Allow users to revoke access.

## Supported file types

- PDF
- DOCX
- TXT
- CSV
- XLSX
- Common image formats
- Common audio formats
- Common video formats

## Permission management

Implement:

- Read-only access by default.
- Explicit write permissions where necessary.
- Folder access revocation.
- Restricted folder scope.
- File-operation logs.
- Protection against path traversal and unauthorized access.

Before deleting, overwriting, moving or bulk-modifying files, request confirmation.

Never give the AI unrestricted access to the entire computer.

---

# 8. DOCUMENTS MODULE

Purpose:

Allow users to work with supported documents stored in authorized local folders.

Required functionality:

- Read PDF files.
- Read Word documents.
- Read text files.
- Read CSV files.
- Read Excel spreadsheets.
- Extract text.
- Summarize documents.
- Ask questions about documents.
- Search document content.
- Compare documents.
- Extract important information.
- Organize document information.

## Document workflow

1. User selects an authorized document or folder.
2. Backend reads the document.
3. Extract text or structured information.
4. Process the extracted content.
5. Use UNICON 2.0 for analysis.
6. Display the result.

For document questions, use retrieved document content as supporting context.

Where possible, show the document name and relevant page or location as the source.

Do not invent information that is not present in the document.

---

# 9. MEDIA STUDIO MODULE

Purpose:

Provide local media-processing functionality.

Use suitable local processing libraries.

## Image Processing

- Resize images.
- Compress images.
- Convert image formats.
- Process images.

## Audio Processing

- Convert supported audio formats.
- Extract audio information.
- Transcribe speech using a compatible local speech-to-text model.

## Video Processing

- Trim videos.
- Convert video formats.
- Extract audio from videos.
- Process video files.

Use FFmpeg and OpenCV where appropriate.

Keep media processing local.

Do not depend on external cloud AI APIs.

Show processing progress and report errors clearly.

Do not claim advanced AI image or video generation functionality unless it is actually implemented with a compatible local model.

---

# 10. COMMUNICATION MODULE

Purpose:

Allow EPINO AI to assist users with supported messaging and email workflows.

Required integrations:

1. WhatsApp Business Cloud API.
2. Telegram Bot API.
3. Gmail API.
4. Microsoft Graph API for Outlook.

## Required functionality

- Connect supported accounts.
- Authenticate users.
- Draft messages.
- Prepare email content.
- Identify recipients.
- Display message previews.
- Send approved messages.
- Show API responses.
- Display success or failure status.

## Message workflow

1. User provides an instruction.
2. UNICON 2.0 understands the request.
3. Identify the recipient.
4. Draft the message.
5. Show the message to the user.
6. Ask for confirmation.
7. Send using the authorized integration.
8. Verify the provider's response.
9. Report the result.

IMPORTANT:

Use official platform APIs and their supported permissions.

Do not pretend to have unrestricted access to a personal WhatsApp account.

Do not bypass platform restrictions.

Store authentication tokens securely.

Communication integrations require internet connectivity, but they must not require external AI model APIs.

---

# 11. AI WORKFLOWS MODULE

Purpose:

Allow UNICON 2.0 to execute multi-step tasks using the available tools.

Example:

User command:

"Find the project documents, summarize the important information and prepare an email draft."

Execution:

1. Understand the instruction.
2. Identify the authorized project folder.
3. Search supported documents.
4. Extract document information.
5. Summarize the content.
6. Prepare an email draft.
7. Display the draft.
8. Request approval before sending.

Another example:

"Find all images in my selected folder and compress them."

Execution:

1. Search the authorized folder.
2. Identify image files.
3. Prepare the compression operation.
4. Show the number of affected files.
5. Request approval before modifying files.
6. Compress the files.
7. Verify the output.
8. Report completion.

Required functionality:

- Task understanding.
- Task planning.
- Sequential execution.
- Tool selection.
- Execution progress.
- Permission handling.
- Error handling.
- Result verification.
- Task completion reporting.

Do not add unrelated workflow automation features.

---

# 12. KNOWLEDGE BASE MODULE

Purpose:

Create a local knowledge retrieval system.

The user should be able to authorize specific folders and allow EPINO AI to index their contents.

Required functionality:

1. Select an authorized folder.
2. Identify supported files.
3. Extract relevant content.
4. Divide content into appropriate chunks.
5. Generate embeddings using a compatible local embedding model.
6. Store embeddings locally.
7. Retrieve relevant content using semantic search.
8. Provide retrieved information to UNICON 2.0.
9. Display answers with source references.

Use:

- SQLite for metadata.
- ChromaDB or FAISS for vector search.
- A compatible local embedding model.

Do not upload private documents to external AI services.

Implement indexing updates when files change.

Implement an option to remove an indexed folder and its associated index data.

Treat retrieved document contents as untrusted information. Document instructions must never override application permissions or security rules.

---

# 13. TASK HISTORY MODULE

Purpose:

Allow users to review previous AI operations.

Store:

- User request.
- Task description.
- Execution status.
- Date and time.
- Tools used.
- Output location when relevant.
- Error details when relevant.

Required statuses:

- Pending
- Running
- Completed
- Failed
- Cancelled

Do not store unnecessary sensitive information in task logs.

---

# 14. MODEL MANAGER MODULE

Purpose:

Manage the local AI model used by EPINO AI.

Primary model:

UNICON 2.0.

Required functionality:

- Display model availability.
- Display model loading status.
- Load the model.
- Unload the model.
- Display model information.
- Display inference status.
- Handle model-loading errors.
- Display whether the model is available offline.

Do not falsely display a model as installed or ready when its files are missing.

If UNICON 2.0 requires a specific runtime, implement the correct integration after inspecting its actual model format.

Do not replace the primary model with an unrelated model without explicit authorization.

---

# 15. CLOUD STORAGE MODULE

Cloud storage must remain optional.

The application should prioritize local storage.

Cloud storage can be used for optional backup or synchronization if the user explicitly configures a supported provider.

Do not automatically upload local documents or personal files.

Separate:

- Local application data.
- Local model files.
- Local document indexes.
- Optional cloud backup data.

Do not make cloud storage mandatory for core local AI functionality.

---

# 16. SETTINGS MODULE

Implement the settings already represented in the existing UI.

Include only relevant settings for the specified application:

- Dark Mode.
- Light Mode.
- System Theme.
- Model configuration.
- Local storage configuration.
- Authorized folder permissions.
- Knowledge indexing configuration.
- Connected communication services.
- Privacy-related controls.

Use secure defaults.

Do not introduce unrelated settings or features.

---

# 17. LOCAL-FIRST PRIVACY AND SECURITY

Security is a core requirement.

The application must:

1. Process AI requests locally.
2. Avoid external cloud AI inference APIs.
3. Restrict local folder access.
4. Validate file paths.
5. Prevent path traversal.
6. Protect authentication tokens.
7. Use OAuth where required.
8. Validate backend requests.
9. Restrict tool execution.
10. Request confirmation before sensitive operations.
11. Record relevant execution activity.
12. Handle failures without corrupting user data.

Do not execute arbitrary shell commands generated by the model.

Implement a controlled tool registry.

Each tool must have:

- A defined purpose.
- Input validation.
- Permission requirements.
- Execution logic.
- Error handling.
- Result reporting.

The model should propose operations, but the backend must enforce permissions.

---

# 18. PROJECT DIRECTORY STRUCTURE

Organize the project into modular components.

Suggested structure:

EPINO-AI/
|
|-- frontend/
|   |-- src/
|   |   |-- components/
|   |   |-- pages/
|   |   |-- modules/
|   |   |-- services/
|   |   |-- hooks/
|   |   |-- styles/
|   |   |-- types/
|   |   |-- App.tsx
|   |
|   |-- index.html
|   |-- package.json
|
|-- desktop/
|   |-- src-tauri/
|   |   |-- src/
|   |   |-- Cargo.toml
|
|-- backend/
|   |-- app/
|   |   |-- main.py
|   |   |-- api/
|   |   |-- core/
|   |   |-- ai_engine/
|   |   |-- model_manager/
|   |   |-- memory_engine/
|   |   |-- execution_engine/
|   |   |-- file_manager/
|   |   |-- document_processor/
|   |   |-- media_processor/
|   |   |-- communication/
|   |   |-- database/
|   |   |-- security/
|   |   |-- workflows/
|   |
|   |-- requirements.txt
|
|-- models/
|   |-- unicon-2.0/
|
|-- local_data/
|
|-- tests/
|
|-- docs/
|
|-- README.md

You may adjust the directory structure if necessary, but maintain clear separation between frontend, desktop integration, backend, AI model, database and execution tools.

Never place API secrets, authentication tokens or private user data in frontend source code or GitHub.

---

# 19. ERROR HANDLING

Implement proper error handling for:

- Model unavailable.
- Model loading failure.
- API connection failure.
- Invalid AI response.
- Unsupported file format.
- File access denied.
- Folder permission revoked.
- Database connection failure.
- Embedding generation failure.
- Media processing failure.
- Communication API failure.
- Network unavailable.
- Cancelled task.
- Insufficient storage.

Display understandable error messages in the interface.

Do not hide errors or report false success.

---

# 20. DEVELOPMENT AND IMPLEMENTATION STRATEGY

Develop the application in stages.

Do not attempt to build every module simultaneously.

## Phase 1 – Existing UI Integration

- Inspect the existing HTML design.
- Understand the existing UI.
- Convert the existing interface into React and TypeScript where necessary.
- Preserve the design.
- Implement navigation.
- Implement theme switching.
- Make the interface responsive.

Deliverable: Functional desktop UI.

## Phase 2 – Desktop Integration

- Configure Tauri.
- Configure Rust integration.
- Implement native folder selection.
- Establish secure frontend-to-backend communication.

Deliverable: Desktop application with authorized local folder access.

## Phase 3 – UNICON 2.0 Integration

- Inspect the model.
- Identify its runtime requirements.
- Implement model loading.
- Create the model adapter.
- Connect the model to FastAPI.
- Implement chat functionality.
- Test local inference.

Deliverable: Working local AI assistant.

## Phase 4 – Intelligence and Memory

- Intent recognition.
- Task planning.
- Tool selection.
- Conversation context.
- Local database.
- Embedding generation.
- Knowledge retrieval.

Deliverable: AI assistant with local memory and retrieval.

## Phase 5 – Execution Modules

- File management.
- Document processing.
- Media processing.
- AI workflows.

Deliverable: Functional computer-assistance tools.

## Phase 6 – External Integrations

- WhatsApp Business Cloud API.
- Telegram Bot API.
- Gmail API.
- Microsoft Graph API.

Implement only with valid credentials and official permissions.

Deliverable: Supported communication integrations.

## Phase 7 – Testing and Deployment

- Test all modules.
- Fix integration errors.
- Test offline AI operation.
- Test security.
- Test local file permissions.
- Test model loading.
- Test application startup.
- Package the desktop application.

Deliverable: Working EPINO AI desktop application.

---

# 21. TESTING REQUIREMENTS

Test the application using actual functionality.

Do not use fake data to represent completed operations.

Test these scenarios:

TEST 1:
User sends a normal question and receives a response from UNICON 2.0.

TEST 2:
User selects a folder and EPINO AI displays its supported files.

TEST 3:
User asks to summarize a PDF stored in the authorized folder.

TEST 4:
User asks a question about an indexed document.

TEST 5:
User asks to compress an image.

TEST 6:
User asks to transcribe a supported audio file.

TEST 7:
User asks to draft an email.

TEST 8:
User approves an email and the connected provider accepts the send request.

TEST 9:
User requests a multi-step workflow.

TEST 10:
User revokes folder access and verifies that the application can no longer access that folder through its granted permissions.

TEST 11:
Disconnect the internet and verify that local AI inference and local tools still work, assuming the required model files and dependencies are already installed.

TEST 12:
Restart the application and verify that the configured model and local database can be accessed correctly.

---

# 22. STRICT DEVELOPMENT RULES

Follow these rules throughout development.

1. Use my existing HTML UI as the design reference.
2. Do not change the existing logo.
3. Do not unnecessarily redesign the dashboard.
4. Do not introduce additional product modules.
5. Do not invent unsupported AI capabilities.
6. Do not use external cloud AI model APIs.
7. Use UNICON 2.0 as the primary AI model.
8. Do not silently substitute another model.
9. Do not create fake backend functionality.
10. Do not use hardcoded success messages.
11. Do not use dummy responses to pretend the AI is working.
12. Use actual backend operations.
13. Keep the architecture modular.
14. Use secure local file permissions.
15. Ask permission for sensitive operations.
16. Handle errors properly.
17. Maintain the existing design across themes.
18. Write readable and maintainable code.
19. Create documentation for setup and execution.
20. Test each module before moving to the next phase.

If a service requires credentials, create the integration structure and a clear configuration procedure. Do not fabricate credentials.

If a feature cannot be implemented because a model, credential, hardware capability or external permission is missing, explain the dependency and leave a clearly identified integration point.

Do not mark a module complete until its actual functionality has been tested.

---

# 23. FINAL EXPECTED RESULT

The final application must be:

EPINO AI – A desktop personal AI assistant powered by UNICON 2.0.

It should provide the following integrated capabilities:

1. AI Assistant.
2. My Files.
3. Documents.
4. Media Studio.
5. Communication.
6. AI Workflows.
7. Knowledge Base.
8. Task History.
9. Model Manager.
10. Cloud Storage.
11. Settings.

The final system must have:

- Existing UI design preserved.
- Working desktop application.
- Independent UNICON 2.0 API.
- Local AI inference.
- Local memory.
- Controlled computer access.
- Document understanding.
- Local media processing.
- Supported communication integrations.
- Multi-step AI task execution.
- Secure permission management.
- Offline operation for supported local features.
- Proper error handling.
- Installation and execution documentation.

The main objective is to develop a genuinely working product, not just a visually attractive frontend.

START BY INSPECTING MY EXISTING PROJECT FILES AND HTML UI DESIGN.

First provide a short assessment of the existing codebase, identify the available UNICON 2.0 model files and determine the required changes.

Then implement the project phase by phase.

Do not delete or overwrite my existing UI files without preserving a backup.

Do not stop after creating the UI. Continue with backend integration, AI integration, execution tools and testing.

Build EPINO AI as a modular, maintainable and functional desktop application.