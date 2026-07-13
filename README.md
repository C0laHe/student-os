# Student OS

Student OS is an AI-powered academic assistant for organizing university emails, deadlines, and academic tasks.

This MVP is built as a local portfolio project. It starts with a mock email sync flow so the dashboard, extraction validation, and persistence can be developed safely before connecting Google OAuth, Gmail, and OpenAI.

## MVP Workflow

1. Connect a Gmail account with read-only Google OAuth.
2. Retrieve a limited number of recent emails.
3. Identify emails that look academically relevant.
4. Extract deadlines, action items, information, and other academic updates.
5. Validate and store extracted items locally.
6. Review items in a dashboard with a link back to the source email.

Calendar synchronization is intentionally out of scope for the initial MVP.

## Tech Stack

- Frontend: React, TypeScript, Vite, Vitest, ESLint
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, SQLite, pytest, Ruff
- External services: Google OAuth, Gmail API read-only access, OpenAI API

## Security Rules

- Do not commit `.env`, `.env.local`, OAuth credentials, API keys, SQLite runtime databases, or token files.
- Use `.env.example` only for variable names and safe placeholder values.
- Do not print secrets in logs, tests, terminal output, or error messages.
- Keep external-service code isolated behind backend service modules.

## Local Setup

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Checks

Backend:

```bash
cd backend
pytest
ruff check .
ruff format --check .
```

Frontend:

```bash
cd frontend
npm run lint
npm run test
npm run build
```

## Current Development Mode

The initial implementation includes a mock sync endpoint for local development:

```text
POST /api/dev/sync-mock
```

Real Gmail and OpenAI integration will use environment variables from a local ignored env file.
