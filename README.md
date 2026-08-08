# AI Intelligent Document Processing POC

This repository contains the POC implementation for an AI Intelligent Document Processing platform.

The current focus is application functionality: secure Python backend APIs, document lifecycle management, OCR/extraction pipeline boundaries, review workflow, search, chat, and a Next.js operator UI.

## Project Structure

```text
backend/   Python FastAPI backend
frontend/  Next.js frontend
plan.md    POC architecture and delivery plan
```

## Backend Quick Start

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

The backend defaults to a local SQLite database for POC convenience. Set `IDP_DATABASE_URL` to a PostgreSQL URL when you are ready to run against PostgreSQL.

## Frontend Quick Start

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

## Notes

- No application caching is included in this POC.
- Deployment and production infrastructure are intentionally out of scope for this phase.
- AI, OCR, embedding, and vector-store providers are isolated behind service boundaries so they can be replaced without changing business workflows.

