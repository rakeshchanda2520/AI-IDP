# Run Guide

This guide explains how to run the AI IDP POC locally with both the Python FastAPI backend and the Next.js frontend.

The project is intentionally POC-focused. It uses a local SQLite database by default, local file storage, and no production infrastructure or caching layer.

## 1. Project Layout

```text
AI IDP/
  backend/     Python FastAPI API
  frontend/    Next.js React UI
  plan.md      POC architecture and development plan
  Run.md       Local run guide
```

## 2. Prerequisites

Install these before running the project:

- Python 3.11 or newer
- Node.js 20 or newer
- npm 10 or newer
- Git, optional but recommended

Check versions:

```powershell
python --version
node --version
npm --version
```

## 3. Environment Configuration

The repository includes `.env.example` at the project root.

For local POC usage, the backend already has safe defaults:

- API runs on `http://localhost:8000`
- Frontend runs on `http://localhost:3000`
- SQLite database file is created locally
- Uploaded files are stored under `backend/storage` unless overridden

Optional: create a local `.env` file at the project root:

```powershell
Copy-Item .env.example .env
```

Important values:

```env
IDP_ENVIRONMENT=local
IDP_SECRET_KEY=replace-with-a-long-random-secret
IDP_DATABASE_URL=sqlite:///./idp_poc.db
IDP_STORAGE_DIR=./storage
IDP_CORS_ORIGINS=["http://localhost:3000"]
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

For the POC, SQLite is enough. Later, `IDP_DATABASE_URL` can be changed to PostgreSQL.

## 4. Backend Setup

Open PowerShell in the project root:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP"
```

Go to the backend:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## 5. Run Backend

From the `backend` folder with the virtual environment activated:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

```text
API base URL:     http://localhost:8000/api/v1
Health check:    http://localhost:8000/api/v1/health
API docs:        http://localhost:8000/docs
OpenAPI schema:  http://localhost:8000/openapi.json
```

The database tables are created automatically on startup for the POC.

The first registered user automatically becomes an administrator. Later registered users become standard users by default.

## 6. Frontend Setup

Open a second PowerShell terminal.

Go to the frontend folder:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP\frontend"
```

Install frontend dependencies:

```powershell
npm install
```

## 7. Run Frontend

From the `frontend` folder:

```powershell
npm run dev
```

Frontend URL:

```text
http://localhost:3000
```

Open this URL in your browser.

## 8. First-Time Usage Flow

1. Start the backend.
2. Start the frontend.
3. Open `http://localhost:3000`.
4. Go to register mode on the login page.
5. Create the first user account.
6. The first user becomes the administrator.
7. Upload a PDF, image, or text document from the Documents page.
8. The backend stores the file and starts document processing.
9. Open the document detail page to inspect OCR text and extracted fields.
10. Use Review for documents requiring human review.
11. Use Chat to ask questions over processed document text.

## 9. Supported Upload Types In Current POC

Current accepted content types:

```text
application/pdf
image/png
image/jpeg
image/jpg
image/tiff
image/bmp
text/plain
```

Current OCR behavior:

- Digital PDFs: text is extracted using `pypdf`.
- Text files: text is read directly.
- Image files: upload is accepted, but real image OCR provider integration is still a next implementation step.

## 10. Validation Commands

Run backend tests:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP\backend"
.\.venv\Scripts\Activate.ps1
python -m pytest
```

Run backend lint:

```powershell
python -m ruff check .
```

Format backend:

```powershell
python -m ruff format .
```

Run frontend type check:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP\frontend"
npm run typecheck
```

Run frontend lint:

```powershell
npm run lint
```

Run frontend production build:

```powershell
npm run build
```

## 11. Stop The Project

In each terminal running a server, press:

```text
Ctrl + C
```

## 12. Local Files Created At Runtime

Backend runtime files may include:

```text
backend/idp_poc.db
backend/storage/
```

These are local POC runtime artifacts and are ignored by Git.

To reset local backend data:

1. Stop the backend.
2. Delete `backend/idp_poc.db`.
3. Delete `backend/storage/`, if you also want to remove uploaded files.
4. Start the backend again.

## 13. Common Troubleshooting

### Backend port already in use

Run the backend on another port:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

Then update the frontend API URL:

```powershell
$env:NEXT_PUBLIC_API_BASE_URL="http://localhost:8001/api/v1"
npm run dev
```

### Frontend port already in use

Run Next.js on another port:

```powershell
npm run dev -- -p 3001
```

### Cannot activate virtual environment

Use:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### Frontend cannot reach backend

Check:

- Backend is running.
- Backend health works at `http://localhost:8000/api/v1/health`.
- Frontend environment uses `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1`.
- CORS includes `http://localhost:3000`.

### Login fails after deleting the database

Register a new user again. The first user in a fresh database becomes administrator.

## 14. Recommended Local Development Routine

Terminal 1:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP\backend"
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd "C:\Users\rahul\OneDrive\Pictures\Documents\AI IDP\frontend"
npm run dev
```

Browser:

```text
http://localhost:3000
```

