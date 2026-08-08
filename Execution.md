# AI IDP (Intelligent Document Processing) - Complete System Execution Guide

## 📋 Table of Contents
1. [System Architecture Overview](#system-architecture-overview)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [Backend Components in Detail](#backend-components-in-detail)
5. [Frontend Components in Detail](#frontend-components-in-detail)
6. [Complete Execution Flow](#complete-execution-flow)
7. [Database Schema](#database-schema)

---

## 🏗️ System Architecture Overview

The AI IDP system is a **FastAPI + Next.js** web application designed to process documents through an intelligent pipeline. The system:

1. **Accepts document uploads** (PDF, images, text files)
2. **Extracts text** using OCR (Optical Character Recognition)
3. **Classifies documents** into types (Invoice, Contract, Resume, etc.)
4. **Extracts key fields** from documents
5. **Validates extracted data** against rules
6. **Routes to human review** if validation fails
7. **Enables RAG-based chat** over processed documents
8. **Maintains audit trail** of all operations

---

## 🛠️ Technology Stack

### Backend
- **Framework**: FastAPI (Python web framework)
- **Database**: SQLAlchemy ORM with SQLite (default)
- **Authentication**: JWT tokens with Argon2 password hashing
- **Document Processing**: PyPDF for PDF extraction
- **Task Queue**: FastAPI BackgroundTasks

### Frontend
- **Framework**: Next.js 14+ (React-based)
- **UI Components**: Custom components with Tailwind CSS
- **API Client**: Fetch-based HTTP client
- **State Management**: React hooks (useState, useEffect)

---

## 📁 Project Structure

```
.
├── backend/                          # FastAPI backend
│   ├── app/
│   │   ├── main.py                  # FastAPI app initialization
│   │   ├── core/
│   │   │   ├── config.py            # Configuration management
│   │   │   ├── security.py          # Auth & password hashing
│   │   │   └── __init__.py
│   │   ├── db/
│   │   │   ├── base.py              # SQLAlchemy base classes
│   │   │   ├── session.py           # DB session management
│   │   │   └── __init__.py
│   │   ├── models/
│   │   │   ├── user.py              # User & Role models
│   │   │   ├── document.py          # Document entity models
│   │   │   ├── chat.py              # Chat & Message models
│   │   │   ├── review.py            # Review workflow models
│   │   │   ├── audit.py             # Audit trail model
│   │   │   ├── enums.py             # Status enumerations
│   │   │   └── __init__.py
│   │   ├── schemas/
│   │   │   ├── auth.py              # Auth request/response schemas
│   │   │   ├── document.py          # Document schemas
│   │   │   ├── chat.py              # Chat schemas
│   │   │   ├── search.py            # Search schemas
│   │   │   ├── review.py            # Review schemas
│   │   │   └── __init__.py
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── auth.py          # /api/v1/auth endpoints
│   │   │   │   ├── documents.py     # /api/v1/documents endpoints
│   │   │   │   ├── chat.py          # /api/v1/chat endpoints
│   │   │   │   ├── review.py        # /api/v1/review endpoints
│   │   │   │   ├── search.py        # /api/v1/search endpoints
│   │   │   │   ├── dashboard.py     # /api/v1/dashboard endpoints
│   │   │   │   ├── health.py        # /api/v1/health endpoint
│   │   │   │   └── __init__.py
│   │   │   ├── deps.py              # Dependency injection
│   │   │   └── __init__.py
│   │   ├── services/
│   │   │   ├── auth_service.py      # User registration & login
│   │   │   ├── document_service.py  # Document upload & retrieval
│   │   │   ├── document_processing_service.py  # Core processing pipeline
│   │   │   ├── ocr_service.py       # Text extraction
│   │   │   ├── classification_service.py       # Document classification
│   │   │   ├── extraction_service.py           # Field extraction
│   │   │   ├── validation_service.py           # Data validation
│   │   │   ├── chat_service.py      # RAG chat implementation
│   │   │   ├── search_service.py    # Document search
│   │   │   ├── review_service.py    # Review workflow
│   │   │   ├── access_control.py    # Authorization
│   │   │   ├── audit_service.py     # Audit logging
│   │   │   ├── field_service.py     # Field management
│   │   │   ├── serializers.py       # Data serialization
│   │   │   └── __init__.py
│   │   ├── workers/
│   │   │   └── document_tasks.py    # Background job processors
│   │   ├── rag/
│   │   │   └── chunking.py          # Text chunking for RAG
│   │   ├── ai/
│   │   │   ├── llm_provider.py      # LLM interface
│   │   │   ├── embedding_provider.py # Embedding interface
│   │   │   └── __init__.py
│   │   └── __init__.py
│   ├── pyproject.toml               # Python dependencies
│   └── .venv/                       # Virtual environment
│
├── frontend/                         # Next.js frontend
│   ├── app/
│   │   ├── layout.tsx               # Root layout wrapper
│   │   ├── page.tsx                 # Dashboard page
│   │   ├── login/
│   │   │   └── page.tsx             # Login page
│   │   ├── documents/
│   │   │   ├── page.tsx             # Documents list
│   │   │   └── [id]/
│   │   │       └── page.tsx         # Document detail view
│   │   ├── chat/
│   │   │   └── page.tsx             # RAG chat interface
│   │   └── review/
│   │       └── page.tsx             # Review dashboard
│   ├── components/                  # React components
│   ├── lib/
│   │   ├── api.ts                   # API client
│   │   ├── types.ts                 # TypeScript types
│   │   └── utils.ts                 # Utility functions
│   ├── hooks/
│   │   ├── use-require-auth.ts      # Auth guard
│   │   └── other hooks...
│   ├── public/                      # Static assets
│   └── package.json                 # Node dependencies
│
├── .env                             # Environment variables
├── .env.example                     # Environment template
├── README.md                        # Project readme
└── Execution.md                     # This file
```

---

## 🔌 Backend Components in Detail

### 1. **Core Configuration (`app/core/config.py`)**
Manages all environment-based settings:
- `app_name`: Application name
- `environment`: Environment (local/production)
- `api_v1_prefix`: API base path (/api/v1)
- `secret_key`: JWT signing key
- `jwt_algorithm`: Algorithm for tokens (HS256)
- `access_token_expire_minutes`: Token expiration (60 mins)
- `database_url`: SQLite connection string
- `storage_dir`: File storage location
- `cors_origins`: Allowed frontend origins
- `max_upload_mb`: Max file size (25 MB)
- `auto_create_tables`: Auto-create DB tables on startup

**Key Function**: `Settings()` - Pydantic model that loads from `.env` file with prefix `IDP_`

---

### 2. **Security (`app/core/security.py`)**
Handles authentication and password management:

**Functions**:
- `hash_password(password: str) -> str`: Hashes password using Argon2
- `verify_password(plain: str, hashed: str) -> bool`: Verifies password against hash
- `create_access_token(subject: str, expires_delta: timedelta | None) -> str`: Creates JWT token
- `decode_access_token(token: str) -> str | None`: Decodes JWT to get user ID

**How it works**:
1. On registration, password is hashed with Argon2 (modern, secure algorithm)
2. On login, provided password is verified against stored hash
3. If valid, JWT token is issued containing user ID
4. On each API call, JWT is decoded to get current user

---

### 3. **Database Models (`app/models/`)**

#### **User Model** (`user.py`)
```python
User:
  - id (UUID)
  - email (unique)
  - full_name
  - hashed_password
  - is_active (boolean)
  - roles (many-to-many with Role)
  - created_at, updated_at (timestamps)

Role:
  - id (UUID)
  - name (ADMINISTRATOR, MANAGER, REVIEWER, STANDARD_USER, API_CLIENT)
  - description
```

**Key Feature**: Role-based access control (RBAC) through user_roles junction table

---

#### **Document Model** (`document.py`)
```python
Document:
  - id (UUID)
  - owner_id (references User)
  - original_filename
  - content_type (mime type)
  - storage_path (file location)
  - status (enum: UPLOADED → FAILED or APPROVED)
  - document_type (invoice, contract, resume, unknown)
  - classification_confidence (0-1 score)
  - page_count
  - ocr_text (full extracted text)
  - extra_metadata (JSON: sha256, size_bytes)
  - pages (1-to-many with DocumentPage)
  - extracted_fields (1-to-many with ExtractedField)
  - chunks (1-to-many with DocumentChunk)

DocumentPage:
  - document_id (FK)
  - page_number
  - text (OCR'd text from this page)
  - image_path (optional)
  - ocr_confidence

ExtractedField:
  - document_id (FK)
  - name (field identifier)
  - value_text (text value)
  - value_json (JSON value for arrays/objects)
  - confidence (extraction confidence)
  - source_page (which page it came from)

DocumentChunk:
  - document_id (FK)
  - chunk_index (chunk sequence)
  - text (chunk content for RAG)
  - embedding_ref (vector DB reference)

ProcessingJob:
  - document_id (FK)
  - status (QUEUED, RUNNING, SUCCEEDED, FAILED)
  - error_message (if failed)
```

**Status Flow**: `UPLOADED` → `QUEUED` → `PROCESSING` → `OCR_COMPLETED` → `CLASSIFIED` → `EXTRACTED` → `VALIDATED/REVIEW_REQUIRED` → `APPROVED/REJECTED`

---

#### **Chat Models** (`chat.py`)
```python
Conversation:
  - id (UUID)
  - user_id (FK)
  - title (conversation name)
  - created_at, updated_at

Message:
  - id (UUID)
  - conversation_id (FK, CASCADE delete)
  - role ("user" or "assistant")
  - content (message text)
  - citations_json (sources for response)
  - is_error (boolean)
```

---

#### **Review Models** (`review.py`)
```python
ReviewTask:
  - document_id (FK)
  - status (OPEN, APPROVED, REJECTED)
  - created_by_id (FK to User)
  - resolution_comment
  - comments (1-to-many with ReviewComment)

ReviewComment:
  - task_id (FK)
  - user_id (FK)
  - comment (text)

ValidationResult:
  - document_id (FK)
  - rule_code (rule identifier)
  - field_name
  - status (PASSED, FAILED, WARNING)
  - message (description)
```

---

### 4. **Authentication Service** (`app/services/auth_service.py`)

**Class: AuthService**

**Methods**:

1. **`ensure_default_roles()`**
   - Creates default roles if they don't exist
   - Roles: ADMINISTRATOR, MANAGER, REVIEWER, STANDARD_USER, API_CLIENT

2. **`register(email, full_name, password) -> User`**
   - Checks if user with email already exists (case-insensitive)
   - First user becomes ADMINISTRATOR, subsequent users are STANDARD_USER
   - Hashes password using Argon2
   - Saves user to database with default role
   - Returns created User object

3. **`authenticate(email, password) -> str`**
   - Finds active user by email (case-insensitive)
   - Verifies provided password against hashed password
   - If valid, returns JWT access token
   - If invalid, raises 401 Unauthorized

---

### 5. **Document Service** (`app/services/document_service.py`)

**Class: DocumentService**

**Allowed file types**: PDF, PNG, JPEG, TIFF, BMP, Plain Text

**Methods**:

1. **`create_from_upload(upload, owner_id)`**
   - Validates file type
   - Sanitizes filename (removes special chars)
   - Creates storage directory if needed
   - Streams file to disk in 1MB chunks (safe for large files)
   - Calculates SHA256 checksum
   - Deduplicates files by checksum
   - Creates Document record with UPLOADED status
   - Returns Document object

2. **`list_documents(owner_id=None)`**
   - If owner_id provided: returns only user's documents
   - If owner_id None: returns all documents (for admins)
   - Ordered by creation time (newest first)

3. **`get_document(document_id)`**
   - Retrieves document by ID
   - Raises 404 if not found

4. **`mark_queued(document)`**
   - Changes status to QUEUED
   - Commits to database

---

### 6. **Document Processing Service** (`app/services/document_processing_service.py`)

**Class: DocumentProcessingService**

**Core Method: `process(document_id, actor_id)`**

This is the **heart of the system**. Complete processing pipeline:

```
1. CLEAR PREVIOUS PROCESSING
   - Delete old pages, fields, validation results, chunks

2. OCR STAGE
   - Call OCRService to extract text from file
   - Support: PDF text extraction, image placeholder, plain text passthrough
   - Store full text in document.ocr_text
   - Create DocumentPage records for each page
   - Set status: OCR_COMPLETED

3. CLASSIFICATION STAGE
   - Call ClassificationService with OCR text
   - Classify document type (invoice, contract, resume, unknown)
   - Store confidence score
   - Set status: CLASSIFIED

4. EXTRACTION STAGE
   - Call ExtractionService with document type and text
   - Extract key fields using regex patterns
   - Create ExtractedField records for each field
   - Build field map for validation
   - Set status: EXTRACTED

5. VALIDATION STAGE
   - Call ValidationService with document type and fields
   - Check required fields per document type
   - Create ValidationResult records
   - If ANY validation fails:
     a. Create ReviewTask (send to human reviewers)
     b. Set status: REVIEW_REQUIRED
   - Else:
     a. Set status: VALIDATED

6. CHUNKING STAGE
   - Split OCR text into chunks for RAG
   - Create DocumentChunk records

7. SUCCESS/FAILURE
   - Mark ProcessingJob as SUCCEEDED or FAILED
   - Audit log the operation
   - Commit all changes
```

**Error Handling**: If any step throws exception, catch it, mark document as FAILED, store error message, audit log, and re-raise

---

### 7. **OCR Service** (`app/services/ocr_service.py`)

**Class: OCRService**

**Method: `extract_text(path, content_type)`**

Processing by file type:
- **PDF**: Uses PyPDF to extract text from each page
- **Text Files**: Direct read with UTF-8 encoding
- **Images**: Placeholder (real OCR would use Tesseract/AWS Textract here)
- **Unsupported**: Returns empty text with note

Returns `OCRResult` with list of page dicts containing:
- page_number
- text (extracted)
- confidence (1.0 for PDFs/text, None for images)
- raw (additional metadata)

---

### 8. **Classification Service** (`app/services/classification_service.py`)

**Class: ClassificationService**

**Method: `classify(text) -> ClassificationResult`**

Uses keyword-based heuristic scoring:

```python
# Score calculation
for each document_type in ['invoice', 'contract', 'resume', 'receipt']:
    score = count of keywords that appear in text
    
Example:
  'invoice' keywords: invoice, invoice number, total amount, tax, due date
  'contract' keywords: agreement, contract, effective date, termination, governing law
  'resume' keywords: resume, curriculum vitae, skills, education, experience
  
# Pick document type with highest score
# Confidence = min(0.95, 0.45 + score * 0.1)
```

If no keywords found, returns "unknown" with 0.2 confidence.

---

### 9. **Extraction Service** (`app/services/extraction_service.py`)

**Class: ExtractionService**

**Method: `extract(document_type, text) -> List[ExtractedValue]`**

Uses regex patterns to extract fields per document type:

**For Invoice**:
- invoice_number: Regex pattern finds "Invoice No: ABC123"
- invoice_date: Finds date patterns (MM/DD/YYYY)
- due_date: Finds "Due Date: MM/DD/YYYY"
- total_amount: Finds currency amounts (handles $ ₹ etc)
- tax_amount: Finds GST/VAT/TAX amounts

**For Contract**:
- effective_date
- expiration_date
- governing_law

**For Resume**:
- email: Email regex pattern
- skills: Comma/pipe-separated list after "Skills:"

Each field includes confidence score (0.55-0.85)

---

### 10. **Validation Service** (`app/services/validation_service.py`)

**Class: ValidationService**

**Method: `validate(document_type, fields) -> List[ValidationIssue]`**

Required fields per type:
- **invoice**: [invoice_number, invoice_date, total_amount]
- **contract**: [effective_date]
- **resume**: [email]

Returns list of ValidationIssues:
- If field missing: FAILED status
- If all required fields present: PASSED status

Used to decide: Document passes validation (VALIDATED) or needs review (REVIEW_REQUIRED)?

---

### 11. **Search Service** (`app/services/search_service.py`)

**Class: SearchService**

**Method: `search(request, document_id=None, owner_id=None) -> List[SearchResult]`**

Simple keyword search implementation:

1. **Filters**:
   - document_type (optional)
   - status (optional)
   - document_id (optional)
   - owner_id (search within user's docs only)

2. **Search Algorithm**:
   - Split query into terms
   - For each document, search in: filename, document_type, ocr_text
   - Score = count of term occurrences
   - Skip documents with score 0

3. **Snippet Generation**:
   - Find first term occurrence
   - Extract 400 character window around it
   - Return as preview

4. **Sorting**: By relevance score (descending)

5. **Limit**: Configurable (default 5)

---

### 12. **Chat Service** (`app/services/chat_service.py`)

**Class: ChatService**

**Method: `answer(request, user_id, owner_id) -> ChatResponse`**

RAG (Retrieval Augmented Generation) implementation:

```
1. GET OR CREATE CONVERSATION
   - If conversation_id in request, fetch existing
   - Else create new conversation with title from first 120 chars of message

2. STORE USER MESSAGE
   - Add Message record with role="user" and user's message

3. RETRIEVE EVIDENCE
   - Call SearchService with user's message as query
   - Retrieve up to 5 matching document chunks
   - Extract snippets and citations

4. BUILD CONTEXT
   - Concatenate all evidence snippets
   - If no evidence: return "No matching context" message

5. CALL LLM
   - Create system prompt: "Answer using document context and cite sources"
   - Create user prompt: "Question: {message}\n\nContext: {evidence}"
   - Call LLMProvider.complete() to get response

6. STORE ASSISTANT MESSAGE
   - Add Message record with role="assistant"
   - Include citations as JSON

7. COMMIT & RETURN
   - Save conversation and messages
   - Return ChatResponse with answer and citations
```

**LLM Provider**: 
- For POC: `DeterministicPOCLLMProvider` (mock that always returns same response)
- For production: Would use OpenAI, Claude, etc.

---

### 13. **Review Service** (`app/services/review_service.py`)

**Class: ReviewService**

**Methods**:

1. **`list_tasks(only_open=True)`**
   - Returns all review tasks (only open ones by default)
   - Ordered by creation time (newest first)

2. **`get_task(task_id)`**
   - Retrieves single review task
   - Raises 404 if not found

3. **`get_validation_results(document_id)`**
   - Returns all validation results for a document

4. **`approve(task_id, actor_id, comment)`**
   - Mark review task as APPROVED
   - Mark document as APPROVED
   - Store reviewer's comment
   - Audit log the action

5. **`reject(task_id, actor_id, comment)`**
   - Mark review task as REJECTED
   - Mark document as REJECTED
   - Store reviewer's comment
   - Audit log the action

6. **`add_comment(task_id, actor_id, comment)`**
   - Add ReviewComment to task
   - Audit log
   - Return comment

---

### 14. **Access Control** (`app/services/access_control.py`)

**Functions**:

1. **`can_view_all_documents(user) -> bool`**
   - Returns True if user has ADMINISTRATOR, MANAGER, or REVIEWER role
   - False otherwise

2. **`can_access_document(user, document) -> bool`**
   - True if user created document (owner)
   - OR user has elevated role (can view all)
   - False otherwise

**Usage**: Authorization checks before document operations

---

### 15. **API Routes** (`app/api/routes/`)

#### **Auth Routes** (`auth.py`)
```
POST /api/v1/auth/register
  - Payload: RegisterRequest {email, full_name, password}
  - Response: UserRead
  - Calls: AuthService.register()

POST /api/v1/auth/login
  - Payload: LoginRequest {email, password}
  - Response: TokenResponse {access_token}
  - Calls: AuthService.authenticate()

GET /api/v1/auth/me
  - Headers: Authorization: Bearer {token}
  - Response: UserRead
  - Returns: Current authenticated user
```

---

#### **Document Routes** (`documents.py`)
```
POST /api/v1/documents (UPLOAD)
  - Files: Multipart file upload
  - Auth: Required
  - Workflow:
    1. DocumentService.create_from_upload()
    2. Mark as QUEUED
    3. Queue background task: process_document_job()
  - Response: DocumentRead

GET /api/v1/documents (LIST)
  - Auth: Required
  - Filters: Based on user role/permissions
  - Response: List[DocumentRead]

GET /api/v1/documents/{document_id} (DETAIL)
  - Auth: Required, access control check
  - Response: DocumentDetail (includes pages, fields, chunks)

GET /api/v1/documents/{document_id}/status
  - Auth: Required
  - Response: Current document status

GET /api/v1/documents/{document_id}/pages
  - Auth: Required
  - Response: List[DocumentPage]

GET /api/v1/documents/{document_id}/fields
  - Auth: Required
  - Response: List[ExtractedField]

PATCH /api/v1/documents/{document_id}/fields
  - Auth: Required
  - Payload: DocumentFieldPatchRequest with new fields
  - Updates extracted fields manually
  - Response: List[ExtractedField]

POST /api/v1/documents/{document_id}/process (REPROCESS)
  - Auth: Required
  - Queues reprocessing of document
  - Response: DocumentStatus
```

---

#### **Chat Routes** (`chat.py`)
```
POST /api/v1/chat (ANSWER QUESTION)
  - Payload: ChatRequest {message, conversation_id?, document_id?}
  - Auth: Required
  - Calls: ChatService.answer()
  - Response: ChatResponse {conversation_id, message, citations}

GET /api/v1/chat/conversations (LIST CONVERSATIONS)
  - Auth: Required
  - Returns: User's conversations
  - Response: List[ConversationRead]

GET /api/v1/chat/conversations/{conversation_id}/messages (LIST MESSAGES)
  - Auth: Required
  - Returns: Messages in conversation
  - Response: List[MessageRead]
```

---

#### **Review Routes** (`review.py`)
```
GET /api/v1/review/tasks (LIST TASKS)
  - Auth: Required REVIEWER/MANAGER/ADMIN role
  - Response: List[ReviewTask]

GET /api/v1/review/tasks/{task_id} (GET TASK)
  - Auth: Required reviewer role
  - Response: ReviewTask with validation results

GET /api/v1/review/documents/{document_id}/validation-results
  - Auth: Required reviewer role
  - Response: List[ValidationResult]

POST /api/v1/review/tasks/{task_id}/approve (APPROVE)
  - Auth: Required reviewer role
  - Payload: ReviewDecisionRequest {comment}
  - Calls: ReviewService.approve()
  - Updates: Document status to APPROVED

POST /api/v1/review/tasks/{task_id}/reject (REJECT)
  - Auth: Required reviewer role
  - Payload: ReviewDecisionRequest {comment}
  - Calls: ReviewService.reject()
  - Updates: Document status to REJECTED

POST /api/v1/review/tasks/{task_id}/comments (ADD COMMENT)
  - Auth: Required reviewer role
  - Payload: ReviewCommentRequest {comment}
  - Calls: ReviewService.add_comment()
  - Response: {id}
```

---

#### **Search Routes** (`search.py`)
```
POST /api/v1/search (SEARCH DOCUMENTS)
  - Payload: SearchRequest {query, document_type?, status?, limit?}
  - Auth: Required
  - Calls: SearchService.search()
  - Response: List[SearchResult]
```

---

#### **Dashboard Routes** (`dashboard.py`)
```
GET /api/v1/dashboard (SUMMARY)
  - Auth: Required
  - Response: DashboardSummary
    - total_documents
    - processed_documents
    - pending_reviews
    - failed_documents
    - documents_by_type (breakdown)
```

---

### 16. **Background Workers** (`app/workers/document_tasks.py`)

**Function: `process_document_job(document_id, actor_id)`**

Called asynchronously from document upload endpoint:

```python
def process_document_job(document_id: str, actor_id: str):
    db = SessionLocal()
    try:
        DocumentProcessingService(db).process(
            document_id=document_id,
            actor_id=actor_id
        )
    finally:
        db.close()
```

Runs full document processing pipeline in background without blocking HTTP response.

---

### 17. **Dependency Injection** (`app/api/deps.py`)

**Key Dependencies**:

1. **`get_db() -> Session`**
   - FastAPI dependency
   - Provides database session
   - Used by all routes that need DB access

2. **`get_current_user(db, token) -> User`**
   - Extracts JWT token from Authorization header
   - Decodes token to get user ID
   - Fetches user from database
   - Returns User object
   - Raises 401 if token invalid

3. **`require_roles(*role_names) -> Callable`**
   - Creates dependency that checks user has specific role
   - Used to protect routes (e.g., review routes)

---

## 🎨 Frontend Components in Detail

### **Architecture**: Next.js 14+ (App Router) with TypeScript

### **Entry Point** (`app/layout.tsx`)
- Root layout wrapper
- Sets up global styles, providers
- Navigation shell (if authenticated)

### **Pages**:

#### 1. **Login Page** (`app/login/page.tsx`)
- Email and password form
- Calls `api.auth.login(email, password)`
- Stores JWT token in localStorage
- Redirects to dashboard on success

#### 2. **Dashboard** (`app/page.tsx`)
- Shows statistics:
  - Total documents
  - Processed documents
  - Pending reviews
  - Failed documents
- Chart: Documents by type
- Calls: `api.dashboard()`

#### 3. **Documents List** (`app/documents/page.tsx`)
- Table of all documents (filtered by user permissions)
- Columns: Filename, Type, Status, Created Date
- File upload form
- Shows status and processing progress
- Calls: `api.documents.list()` and `api.documents.upload(file)`

#### 4. **Document Detail** (`app/documents/[id]/page.tsx`)
- Full document view
- OCR'd text display
- Extracted fields table with manual edit capability
- Document pages/images
- Processing status and history
- Calls: `api.documents.get(id)`, `api.documents.getFields(id)`, `api.documents.updateFields(id, fields)`

#### 5. **Chat Interface** (`app/chat/page.tsx`)
- Conversation list sidebar
- Message thread with user/assistant messages
- Citations for assistant responses with document links
- Query input field
- Calls: `api.chat.answer()`, `api.chat.conversations.list()`, `api.chat.messages.list()`

#### 6. **Review Dashboard** (`app/review/page.tsx`)
- List of pending review tasks
- Validation issues display
- Approve/Reject buttons
- Comment input
- Calls: `api.review.tasks.list()`, `api.review.tasks.approve()`, `api.review.tasks.reject()`, `api.review.tasks.addComment()`

---

## 🔄 Complete Execution Flow

### **Flow 1: User Registration & Login**

```
USER → Frontend Login Form
  ↓
User enters: email, password, full name
  ↓
Frontend calls: POST /api/v1/auth/register
  ↓
Backend (AuthService.register):
  1. Check if email exists → error if yes
  2. Hash password with Argon2
  3. Create User record with default role
     (First user: ADMINISTRATOR, others: STANDARD_USER)
  4. Save to database
  ↓
Frontend receives: UserRead {id, email, full_name}
  ↓
Frontend calls: POST /api/v1/auth/login
  ↓
Backend (AuthService.authenticate):
  1. Find user by email
  2. Verify password hash
  3. Create JWT token containing user ID
  4. Return token
  ↓
Frontend receives: TokenResponse {access_token}
  ↓
Frontend stores token in localStorage
  ↓
Frontend redirects to: /dashboard
  ↓
All subsequent requests include: Authorization: Bearer {token}
```

---

### **Flow 2: Document Upload & Processing**

```
USER → Documents Page
  ↓
User selects file and clicks "Upload"
  ↓
Frontend calls: POST /api/v1/documents (multipart file upload)
  ↓
Backend (DocumentService.create_from_upload):
  1. Validate file type (PDF, PNG, JPEG, TIFF, BMP, TXT)
  2. Sanitize filename
  3. Stream file to disk in 1MB chunks
  4. Calculate SHA256 checksum
  5. Create Document record with status: UPLOADED
  6. Audit log: "document.uploaded"
  ↓
Backend queues background task: process_document_job(document_id)
  ↓
Frontend receives: DocumentRead {id, status: UPLOADED, ...}
  ↓
Frontend shows status: "Uploading" → "Processing"
  ↓
[MEANWHILE - BACKGROUND JOB STARTS]
  ↓
Backend Worker (DocumentProcessingService.process):
  
  Step 1 - OCR:
    1. Load document file from disk
    2. Call OCRService.extract_text()
    3. For PDFs: Use PyPDF to extract text per page
    4. Create DocumentPage records for each page
    5. Store full text in document.ocr_text
    6. Update status: OCR_COMPLETED
  
  Step 2 - Classification:
    1. Call ClassificationService.classify(ocr_text)
    2. Score keywords in text to determine type
    3. Possible types: invoice, contract, resume, unknown
    4. Store document_type and confidence
    5. Update status: CLASSIFIED
  
  Step 3 - Extraction:
    1. Call ExtractionService.extract(document_type, ocr_text)
    2. Use regex patterns to find fields
    3. For invoice: invoice_number, date, total, tax, etc.
    4. Create ExtractedField records
    5. Update status: EXTRACTED
  
  Step 4 - Validation:
    1. Call ValidationService.validate(document_type, fields)
    2. Check required fields based on document type
    3. Create ValidationResult records
    4. If validation fails:
         → Create ReviewTask (send to human reviewers)
         → Update status: REVIEW_REQUIRED
       Else:
         → Update status: VALIDATED
  
  Step 5 - Chunking:
    1. Split OCR text into chunks (for RAG search)
    2. Create DocumentChunk records
  
  Step 6 - Complete:
    1. Mark ProcessingJob as SUCCEEDED
    2. Audit log: "document.processed"
    3. Commit all changes
  
  If error occurs:
    1. Update status: FAILED
    2. Store error message in ProcessingJob
    3. Audit log: "document.processing_failed"
    4. Re-raise exception
  ↓
Frontend polls status endpoint:
  GET /api/v1/documents/{id}/status
  ↓
Frontend displays updated status in UI
  ↓
When processing complete:
  Frontend shows: Document type, confidence, extracted fields
  Frontend shows: "Needs Review" badge (if validation failed)
```

---

### **Flow 3: Document Review (If Validation Failed)**

```
USER (Reviewer) → Review Dashboard
  ↓
Frontend calls: GET /api/v1/review/tasks
  ↓
Backend returns: List of ReviewTask with status: OPEN
  ↓
Frontend displays:
  - Document filename
  - Validation failures
  - Extracted fields
  - Review comment form
  ↓
Reviewer reads validation issues
  ↓
Reviewer can:
  
  Option A - APPROVE:
    Reviewer clicks "Approve"
    Frontend calls: POST /api/v1/review/tasks/{id}/approve
    Backend (ReviewService.approve):
      1. Update ReviewTask status: APPROVED
      2. Update Document status: APPROVED
      3. Store reviewer comment
      4. Audit log: "review.approved"
    Frontend updates: Document now shows "Approved" badge
  
  Option B - REJECT:
    Reviewer clicks "Reject"
    Frontend calls: POST /api/v1/review/tasks/{id}/reject
    Backend (ReviewService.reject):
      1. Update ReviewTask status: REJECTED
      2. Update Document status: REJECTED
      3. Store reviewer comment
      4. Audit log: "review.rejected"
    Frontend updates: Document shows "Rejected" badge
  
  Option C - ADD COMMENT:
    Reviewer types comment and clicks "Add Comment"
    Frontend calls: POST /api/v1/review/tasks/{id}/comments
    Backend (ReviewService.add_comment):
      1. Create ReviewComment record
      2. Audit log: "review.comment_added"
    Frontend shows: Comment in thread
```

---

### **Flow 4: RAG Chat Over Documents**

```
USER → Chat Page
  ↓
User types question about document(s)
User optionally selects specific document
  ↓
Frontend calls: POST /api/v1/chat
  Payload: {message, conversation_id?, document_id?}
  ↓
Backend (ChatService.answer):
  
  Step 1 - Conversation:
    1. If conversation_id provided: fetch existing conversation
    2. Else: create new conversation with title from message
  
  Step 2 - Store user message:
    1. Create Message record (role: "user")
  
  Step 3 - Search (Retrieval):
    1. Call SearchService.search(message as query)
    2. Search in OCR text of all user's documents
    3. Find up to 5 matching chunks/snippets
    4. Include metadata: document_id, filename, snippet text
  
  Step 4 - Context building:
    1. Concatenate all evidence snippets
    2. Build citations list with document links
  
  Step 5 - LLM call:
    1. Build system prompt: "Answer using context, cite sources"
    2. Build user prompt: "Question: {message}\n\nContext: {evidence}"
    3. Call LLMProvider.complete()
    4. Get response text
    5. If no evidence: return "No matching context" message
  
  Step 6 - Store assistant message:
    1. Create Message record (role: "assistant")
    2. Store answer text
    3. Store citations as JSON
  
  Step 7 - Return:
    1. Return ChatResponse with conversation_id, answer, citations
  ↓
Frontend receives: ChatResponse
  ↓
Frontend displays:
  - Assistant message
  - Citations as clickable links to documents
  - User can click citation → navigate to document page
  ↓
Conversation persists:
  User can continue asking follow-up questions in same conversation
  All messages stored in database
  User can later review conversation history
```

---

### **Flow 5: Document Search**

```
USER → Search Box (in Documents or Chat)
  ↓
User enters search query: "invoice from ABC Corp"
  ↓
Frontend calls: POST /api/v1/search
  Payload: {query: "invoice from ABC Corp", limit: 5}
  ↓
Backend (SearchService.search):
  
  Step 1 - Parse query:
    Split into terms: ["invoice", "from", "abc", "corp"]
  
  Step 2 - Filter documents:
    Load all documents matching filters:
    - Owner ID (user's own docs or all if admin)
    - Document type (optional filter)
    - Status (optional filter)
  
  Step 3 - Score documents:
    For each document:
      Search haystack: filename + document_type + ocr_text
      Score = count of matching terms
      If score > 0: include in results
  
  Step 4 - Extract snippets:
    For each result document:
      Find first term occurrence in text
      Extract 400-char window around it
      Return as preview snippet
  
  Step 5 - Sort and limit:
    Sort by score (highest first)
    Return top 5 results
  
  Return: List[SearchResult] with:
    - document_id
    - filename
    - document_type
    - status
    - snippet preview
    - score
    - created_at
  ↓
Frontend displays: Search results in list
  ↓
User clicks result → Navigate to document detail page
```

---

## 🗄️ Database Schema

### **Tables**:

| Table | Purpose | Key Relationships |
|-------|---------|-------------------|
| users | User accounts | Has many roles (M2M), owns documents |
| roles | User roles | Has many users (M2M) |
| user_roles | Join table | Links users to roles |
| documents | Uploaded documents | Owned by user, has pages/fields/chunks |
| document_pages | OCR pages | Belongs to document |
| extracted_fields | Extracted data | Belongs to document |
| document_chunks | RAG chunks | Belongs to document |
| processing_jobs | Job tracking | References document |
| conversations | Chat threads | Owned by user, has messages |
| messages | Chat messages | Belongs to conversation |
| review_tasks | Pending reviews | References document |
| review_comments | Review comments | Belongs to review_task |
| validation_results | Validation issues | References document |
| audit_log | Activity trail | References user/entity |

### **Key Constraints**:
- All IDs are UUIDs (universally unique)
- Timestamps (created_at, updated_at) on all tables
- Cascade deletes on foreign keys where appropriate
- Unique constraints on email, role names
- Indexes on frequently filtered columns (owner_id, status, document_type)

---

## 🚀 Startup & Initialization

When backend starts (`python -m uvicorn app.main:app`):

1. **Lifespan Handler (`@asynccontextmanager`)**:
   - If `auto_create_tables=True`: SQLAlchemy creates all tables
   - Creates storage directory if it doesn't exist
   - Application ready to accept requests

2. **CORS Middleware**:
   - Allows requests from configured origins (e.g., http://localhost:3000)
   - Allows all HTTP methods and headers

3. **Routes Mounted**:
   - All API routes registered under `/api/v1` prefix
   - FastAPI auto-generates OpenAPI docs at `/docs`

---

## 🔐 Security Considerations

1. **Authentication**: JWT tokens valid for 60 minutes
2. **Password Hashing**: Argon2 (modern, resistant to GPU attacks)
3. **Authorization**: Role-based access control (RBAC)
4. **File Upload**: 
   - File type whitelist
   - Size limit (25 MB)
   - Filename sanitization
   - Checksum deduplication
5. **Audit Trail**: All significant actions logged with actor ID
6. **Database**: 
   - Parameterized queries (SQLAlchemy prevents SQL injection)
   - Cascade deletes prevent orphaned records

---

## 📊 Document Status Progression

```
        ┌──────────────┐
        │  UPLOADED    │ (user uploads file)
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │  QUEUED      │ (background job queued)
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │ PROCESSING   │ (job running)
        └──────┬───────┘
               │
               ▼
        ┌──────────────────┐
        │ OCR_COMPLETED    │ (text extracted)
        └──────┬───────────┘
               │
               ▼
        ┌──────────────┐
        │ CLASSIFIED   │ (document type determined)
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │ EXTRACTED    │ (fields extracted)
        └──────┬───────┘
               │
               ▼
        ┌──────────────────────────────────────┐
        │     VALIDATION DECISION              │
        └──────┬───────────────────────┬───────┘
               │ Pass                  │ Fail
               ▼                       ▼
        ┌──────────────┐       ┌──────────────────┐
        │ VALIDATED    │       │ REVIEW_REQUIRED  │
        │   (Final)    │       │   (to reviewer)  │
        └──────┬───────┘       └──────┬───────────┘
               │                      │
               │                      ▼
               │             ┌────────────────────┐
               │             │   [Reviewer]       │
               │             │ Approve / Reject   │
               │             └────────┬────┬──────┘
               │                      │    │
               │              Pass    │    │   Reject
               │                      ▼    ▼
               │            ┌──────────┐  ┌────────────┐
               └───────────▶│ APPROVED │  │ REJECTED   │
                            └──────────┘  └────────────┘
                                (Final)       (Final)
                            
        [FAILED] - if any step throws exception
```

---

## 🎯 Key Takeaways

1. **Modular Architecture**: Clear separation of concerns (routes, services, models)
2. **Pipeline-based**: Document processing flows through discrete stages
3. **Async Processing**: Long-running tasks don't block API responses
4. **RAG Implementation**: Search + LLM for intelligent document queries
5. **Review Workflow**: Human-in-the-loop validation for quality
6. **Audit Trail**: Complete traceability of operations
7. **Role-based Access**: RBAC for multi-user scenarios

---

## 📝 Running the System

### **Backend**:
```bash
cd backend
pip install -e .
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### **Frontend**:
```bash
cd frontend
npm install
npm run dev  # http://localhost:3000
```

### **First Run**:
1. Backend creates SQLite DB and tables
2. Frontend loads at http://localhost:3000
3. Register new user (becomes ADMINISTRATOR)
4. Upload test document
5. Watch processing in dashboard
6. Use chat to query documents

---

*End of Execution Guide*
