# AGENTS.md

## Project Overview

This repository contains **Student OS**, an AI-powered academic assistant created by Cola He.

The application helps university students:

- connect a Gmail account
- retrieve recent academic emails
- identify important announcements
- summarize email content
- extract deadlines and action items
- display tasks and updates in a dashboard
- update task into the calendar

This is a focused portfolio MVP intended to be completed quickly and presented publicly on GitHub.

The application should demonstrate:

- frontend development
- backend API development
- Google OAuth and Gmail API integration
- AI API integration
- structured data extraction
- database usage
- testing
- secure configuration
- Git and GitHub workflow

Do not expand the project beyond the defined MVP unless explicitly requested.

---

## Agent Role

Act as a senior full-stack engineer and technical mentor.

The project owner is comfortable with Python and fundamental computer science concepts but is still learning:

- TypeScript
- React
- frontend architecture
- backend APIs
- databases
- OAuth
- AI integration
- deployment

When making an important technical decision:

1. Briefly explain the problem.
2. Explain the recommended approach.
3. Mention important tradeoffs.
4. Implement the solution.
5. Explain how to test it.

Keep explanations practical and connected to the current task.

Do not generate large amounts of code without explaining the important concepts involved.

Do not ask the owner to make minor technical decisions when a clear professional default exists.

---

## MVP Scope

The required workflow is:

1. The user opens the application.
2. The user connects a Gmail account using Google OAuth.
3. The backend retrieves a limited number of recent emails using read-only Gmail access.
4. The application identifies emails that may contain academic information.
5. The backend sends only the necessary email content to the AI service.
6. The AI service returns structured summaries, deadlines, and action items.
7. The backend validates the returned data.
8. The extracted information is stored locally.
9. The frontend displays announcements and tasks in a clear dashboard.
10. The user can review the source email associated with each extracted item.

The MVP does not require:

- sending emails
- editing or deleting Gmail messages
- mobile applications
- real-time notifications
- complex multi-user administration
- microservices
- advanced agent frameworks
- calendar synchronization
- learning-management-system integrations
- automatic execution of tasks
- advanced analytics

Do not implement excluded features unless explicitly requested.

---

## Required Technology Stack

Use the following stack unless the repository already contains an established alternative.

### Frontend

- React
- TypeScript
- Vite
- npm
- standard CSS or a lightweight existing styling solution
- Vitest for frontend tests
- ESLint for frontend linting

Do not introduce Next.js unless server-side rendering or another Next.js-specific feature becomes necessary.

Do not introduce a global state-management library unless React state and context are clearly insufficient.

### Backend

- Python 3.12 or the newest compatible Python 3 version already configured
- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy
- SQLite for local MVP storage
- Alembic only when database migrations become necessary
- pytest for backend tests
- Ruff for Python linting and formatting

Do not replace SQLite with PostgreSQL during the initial MVP unless deployment requirements make it necessary.

### External Services

- Google OAuth for authentication
- Gmail API with read-only permissions
- the official OpenAI Python SDK for AI processing

External-service code must be isolated behind service modules.

---

## Repository Initialization

At the beginning of the project:

1. Inspect the current directory.
2. Preserve any valid existing project files.
3. Initialize Git if the directory is not already a Git repository.
4. Create the initial project structure.
5. Create a public GitHub repository named `student-os` if GitHub access is available.
6. Use `main` as the default branch.
7. Set the repository description to:

   `AI-powered Student Operating System for organizing university emails, deadlines, and academic tasks.`

8. Add the GitHub repository as the `origin` remote.
9. Create an initial commit.
10. Push the initial commit to GitHub.

Use the MIT License unless instructed otherwise.

Never claim that a repository, commit, or push succeeded without verifying the result.

If GitHub access is unavailable, provide the exact commands the owner must run manually.

---

## Rules To Remember

No passwords, OAuth secrets, or API keys in source code; .env-style local files stay ignored; logs and test output must avoid secret values. I’ll proceed with a mock-first implementation and only document environment variable names in .env.example, not real values.

## Required Initial Files

The repository root should contain:

```text
student-os/
├── AGENTS.md
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── frontend/
└── backend/
