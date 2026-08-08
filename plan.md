# AI IDP POC Development Plan

## 1. POC Objective

Build a proof-of-concept AI Intelligent Document Processing platform that can upload business documents, extract text and structured data, validate results, support human review, and allow users to ask questions over uploaded documents using conversational AI.

This POC will focus on application functionality and AI workflow validation. It will not include production infrastructure, deployment planning, Kubernetes, advanced caching, or enterprise-scale optimization at this stage.

## 2. Scope For POC

### Included

- User authentication
- Basic role-based access control
- Document upload
- PDF and image document support
- OCR processing
- Document classification
- Structured information extraction
- Validation rules
- Human review workflow
- Keyword and semantic search
- Conversational AI over documents
- Dashboard with basic metrics
- Audit logging at application level

### Excluded For Now

- Caching layer
- Kubernetes
- Production deployment architecture
- Cloud deployment setup
- Advanced DevOps pipeline
- Multi-region scaling
- Advanced enterprise SSO
- Email ingestion
- ERP integration
- Mobile app
- Real-time collaboration

## 3. Recommended POC Technology Stack

### Frontend

- Next.js
- React
- Tailwind CSS

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic

### Database

- PostgreSQL

### AI And Document Processing

- OCR: PaddleOCR or EasyOCR
- LLM: OpenAI-compatible provider, with abstraction for future providers
- Embeddings: OpenAI embeddings or local embedding model
- Vector Database: Qdrant
- Agent / Workflow Layer: LangGraph, if agent orchestration is needed in the POC

### Background Processing

- Celery
- Redis as queue broker only

Note: Redis will only be used for background job queueing in the POC, not for application caching.

## 4. High-Level Architecture

```text
User
  |
  v
Frontend: Next.js + React
  |
  v
Backend API: Python FastAPI
  |
  +--> Auth And RBAC
  |
  +--> Document Upload Service
  |
  +--> Document Processing Orchestrator
  |       |
  |       v
  |     Background Workers: Celery
  |       |
  |       +--> OCR
  |       +--> Classification
  |       +--> Field Extraction
  |       +--> Validation
  |       +--> Embedding Generation
  |
  +--> Search Service
  |
  +--> Conversational AI Service
  |
  +--> Human Review Service
  |
  v
Storage Layer
  |
  +--> PostgreSQL: users, documents, extracted data, review tasks, audit logs
  +--> Local/Object File Storage: uploaded files and generated page images
  +--> Qdrant: document embeddings
```

## 5. Main Application Modules

### 5.1 Authentication And User Management

Purpose:

- Allow users to log in and access the system based on role.

POC features:

- Register user
- Login user
- JWT access token
- Password hashing
- Basic roles:
  - Administrator
  - Manager
  - Reviewer
  - Standard User

Backend modules:

- `auth`
- `users`
- `roles`

APIs:

- `POST /auth/register`
- `POST /auth/login`
- `GET /auth/me`

## 5.2 Document Upload

Purpose:

- Allow users to upload documents and start the processing workflow.

POC features:

- Upload PDF
- Upload image files
- Store uploaded file
- Create document record
- Start background processing job
- Track document status

Document statuses:

```text
UPLOADED
QUEUED
PROCESSING
OCR_COMPLETED
CLASSIFIED
EXTRACTED
VALIDATED
REVIEW_REQUIRED
APPROVED
REJECTED
FAILED
```

APIs:

- `POST /documents`
- `GET /documents`
- `GET /documents/{document_id}`
- `GET /documents/{document_id}/status`

## 5.3 OCR Processing

Purpose:

- Convert scanned or digital documents into machine-readable text.

POC features:

- Convert PDF pages to images
- Run OCR on each page
- Store page text
- Store OCR confidence where available
- Store page-level OCR output

Backend modules:

- `ocr_service`
- `page_service`
- `document_processing_worker`

Output:

- Full document text
- Page-wise text
- OCR confidence
- Page images for review UI

## 5.4 Document Classification

Purpose:

- Identify the document type automatically.

POC document types:

- Invoice
- Contract
- Resume
- Receipt
- Unknown

Approach:

- Start with LLM-based classification or simple hybrid rule + LLM classification.
- Store classification result and confidence score.

Output:

- Document type
- Classification confidence
- Classification explanation, optional

## 5.5 Information Extraction

Purpose:

- Extract structured fields from documents based on document type.

POC extraction priority:

1. Invoice
2. Contract
3. Resume

Invoice fields:

- Invoice number
- Vendor name
- Customer name
- Invoice date
- Due date
- Currency
- Tax amount
- Line items
- Total amount

Contract fields:

- Parties
- Effective date
- Expiration date
- Renewal clause
- Payment terms
- Governing law
- Termination clause

Resume fields:

- Name
- Email
- Skills
- Experience
- Education

Approach:

- Use document-type-specific extraction schemas.
- Use LLM structured output.
- Store extracted fields with confidence and source page reference.

## 5.6 Validation Engine

Purpose:

- Validate extracted data and decide whether a document can be approved or needs review.

POC validation rules:

- Required fields are present
- Date values are valid
- Currency values are valid
- Invoice total is present
- Duplicate invoice number check
- Low-confidence extraction check

Validation result statuses:

```text
PASSED
FAILED
WARNING
```

Routing rule:

- If validation fails or confidence is low, create a human review task.
- If validation passes, mark document as validated.

## 5.7 Human Review

Purpose:

- Allow reviewers to inspect documents, correct extracted values, and approve or reject results.

POC features:

- Review queue
- Document preview
- Extracted fields panel
- Editable extracted fields
- Confidence highlighting
- Approve document
- Reject document
- Add comments

APIs:

- `GET /review/tasks`
- `GET /review/tasks/{task_id}`
- `PATCH /documents/{document_id}/fields`
- `POST /review/tasks/{task_id}/approve`
- `POST /review/tasks/{task_id}/reject`
- `POST /review/tasks/{task_id}/comments`

## 5.8 Search

Purpose:

- Allow users to find documents using text, metadata, and meaning-based search.

POC search types:

- Keyword search
- Metadata filter search
- Semantic search using embeddings

Filters:

- Document type
- Status
- Upload date
- Vendor
- Amount

APIs:

- `POST /search`
- `POST /search/semantic`

## 5.9 Conversational AI

Purpose:

- Allow users to ask natural-language questions over uploaded documents.

Example questions:

- Summarize this contract.
- Find invoices above 100000.
- Which contracts expire this month?
- Compare this invoice with another document.
- Explain why this invoice failed validation.
- Show documents mentioning confidential.

POC approach:

- Use retrieval-augmented generation.
- Retrieve relevant document chunks from Qdrant.
- Retrieve structured fields from PostgreSQL where needed.
- Send combined context to the LLM.
- Return answer with source document and page citations.

APIs:

- `POST /chat`
- `GET /chat/conversations`
- `GET /chat/conversations/{conversation_id}/messages`

## 5.10 Dashboard

Purpose:

- Give users and admins visibility into document processing.

POC widgets:

- Total documents uploaded
- Documents processed
- Documents failed
- Pending review tasks
- Approved documents
- Average processing time
- Documents by type

API:

- `GET /dashboard/summary`

## 6. Data Model Plan

### Core Tables

```text
users
roles
user_roles
documents
document_pages
ocr_results
document_types
extracted_fields
validation_results
review_tasks
review_comments
conversations
messages
document_chunks
audit_logs
processing_jobs
```

### Key Entity Responsibilities

`documents`

- Stores document metadata, status, file path, document type, owner, and timestamps.

`document_pages`

- Stores page number, page image path, OCR status, and extracted page text.

`ocr_results`

- Stores raw OCR output and confidence data.

`extracted_fields`

- Stores extracted structured fields as key-value records with confidence and source references.

`validation_results`

- Stores validation rule results for each document.

`review_tasks`

- Stores review workflow status and assigned reviewer.

`document_chunks`

- Stores chunk metadata linked to vector embeddings in Qdrant.

`audit_logs`

- Stores important user and system actions.

## 7. Backend Folder Structure

```text
backend/
  app/
    main.py
    api/
      routes/
        auth.py
        documents.py
        review.py
        search.py
        chat.py
        dashboard.py
    core/
      config.py
      security.py
      permissions.py
    db/
      session.py
      base.py
    models/
      user.py
      role.py
      document.py
      page.py
      extracted_field.py
      validation_result.py
      review_task.py
      conversation.py
      audit_log.py
    schemas/
      auth.py
      document.py
      review.py
      search.py
      chat.py
    services/
      auth_service.py
      document_service.py
      ocr_service.py
      classification_service.py
      extraction_service.py
      validation_service.py
      review_service.py
      search_service.py
      chat_service.py
      audit_service.py
    ai/
      llm_provider.py
      embedding_provider.py
      prompts/
        classification.py
        extraction_invoice.py
        extraction_contract.py
        extraction_resume.py
        chat.py
    workers/
      celery_app.py
      document_tasks.py
    rag/
      chunking.py
      vector_store.py
      retriever.py
    tests/
  alembic/
```

## 8. Frontend Folder Structure

```text
frontend/
  app/
    login/
    dashboard/
    documents/
    documents/[id]/
    review/
    chat/
    admin/
  components/
    layout/
    documents/
    review/
    chat/
    dashboard/
    common/
  lib/
    api.ts
    auth.ts
    types.ts
  hooks/
    use-auth.ts
    use-documents.ts
    use-chat.ts
```

## 9. Processing Workflow

```text
1. User uploads document.
2. Backend stores file and creates document record.
3. Backend creates processing job.
4. Worker converts document pages if required.
5. Worker runs OCR.
6. Worker classifies document.
7. Worker extracts fields based on document type.
8. Worker validates extracted fields.
9. Worker creates embeddings and indexes chunks.
10. Worker updates document status.
11. If validation failed or confidence is low, review task is created.
12. Reviewer approves or rejects document.
13. Approved document becomes available for search and chat.
```

## 10. Conversational AI Workflow

```text
1. User asks a question.
2. Backend stores user message.
3. System detects question type:
   - document-specific
   - cross-document
   - validation-related
   - analytics-style
4. Search service retrieves relevant structured data from PostgreSQL.
5. RAG retriever retrieves relevant chunks from Qdrant.
6. LLM receives question, retrieved context, and citation metadata.
7. LLM returns answer.
8. Backend stores assistant response.
9. Frontend displays answer with citations.
```

## 11. Milestone Plan

### Milestone 1: Project Skeleton

Deliverables:

- Backend FastAPI app
- Frontend Next.js app
- PostgreSQL connection
- Basic environment configuration
- Health check API

### Milestone 2: Auth And Users

Deliverables:

- Register
- Login
- JWT auth
- Password hashing
- Basic roles
- Protected APIs

### Milestone 3: Document Upload

Deliverables:

- Upload API
- Upload UI
- Document list
- Document detail page
- Document status tracking

### Milestone 4: OCR Pipeline

Deliverables:

- Background job setup
- PDF/image processing
- OCR extraction
- Page text storage
- Document preview support

### Milestone 5: Classification And Extraction

Deliverables:

- Document classifier
- Invoice extraction
- Contract extraction
- Resume extraction
- Extracted fields API
- Extracted fields UI

### Milestone 6: Validation And Review

Deliverables:

- Validation rules
- Validation result API
- Review queue
- Editable fields
- Approve/reject workflow
- Comments

### Milestone 7: Search

Deliverables:

- Keyword search
- Metadata filters
- Text chunking
- Embedding generation
- Semantic search

### Milestone 8: Conversational AI

Deliverables:

- Chat API
- Chat UI
- RAG retrieval
- Conversation history
- Source citations
- Validation explanation questions

### Milestone 9: Dashboard And Audit

Deliverables:

- Dashboard summary API
- Dashboard UI
- Audit logs for key actions

## 12. POC Success Criteria

The POC will be considered successful if it can:

- Upload PDF/image documents.
- Extract OCR text from uploaded documents.
- Classify at least invoices, contracts, and resumes.
- Extract structured fields from invoices.
- Validate extracted invoice data.
- Route failed or low-confidence documents to human review.
- Allow reviewers to edit and approve extracted fields.
- Search documents by keyword and semantic meaning.
- Answer natural-language questions over uploaded documents.
- Show citations for chat answers.
- Display dashboard metrics.

## 13. Recommended Build Order

1. Backend project setup
2. Database models and migrations
3. Authentication
4. Document upload
5. OCR pipeline
6. Classification
7. Invoice extraction
8. Validation
9. Human review
10. Search
11. Conversational AI
12. Dashboard

## 14. Important Design Principles

- Keep the backend Python-first and modular.
- Keep AI providers replaceable using provider interfaces.
- Keep document processing asynchronous.
- Store original files separately from extracted data.
- Store structured data in PostgreSQL.
- Store semantic embeddings in Qdrant.
- Keep validation deterministic wherever possible.
- Use LLMs for extraction and reasoning, not for simple rule checks.
- Do not introduce caching in the POC.
- Do not focus on production infrastructure or deployment in the POC.

