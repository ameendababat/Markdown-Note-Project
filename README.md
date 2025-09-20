#📝 Markdown Note‑Taking Backend ** FastAPI + PostgreSQL **
Backend service for creating, managing and sharing Markdown notes with revision history, folder organization, grammar checks, and rendered HTML delivery.

# Project Overview

This repository implements the backend for a Markdown note‑taking application using FastAPI and PostgreSQL. It supports user authentication, notes CRUD with soft delete, per‑note revision history, folder nesting, tagging, grammar checks (persisted), and a sanitized rendered HTML endpoint with caching support.

The service aims to be production‑ready with migrations, background tasks (for grammar checks and other workflows), and Docker artifacts for easy deployment.


---

##🚀 Features

- User registration and JWT authentication (access + refresh tokens).

- Notes: create, read, update, soft‑delete, list with pagination and filters.

- Revisions: automatic/explicit revision creation and ability to restore prior versions.

- Folders: nested folders (parent-child), per‑user ownership and folder tree endpoint.

- Grammar checks: integrate with a grammar service (e.g., LanguageTool); store results and support apply‑fixes endpoint.

- Markdown rendering endpoint with sanitization (HTML) and caching (ETag support).

- Background worker hooks for long-running tasks.

- OpenAPI (Swagger) docs.

---

## API Endpoints

**Notes**

- GET /notes — list notes (pagination, filters)

- POST /notes — create a new note

- GET /notes/{id} — get note by id

- PUT /notes/{id} — update note (creates revision)

- DELETE /notes/{id} — soft delete

- GET /notes/{id}/revisions — list revisions

- GET /notes/{id}/render — return sanitized HTML + caching (ETag)

**Folders**

- GET /folders — list

- GET /folders/tree — nested folder tree

- POST /folders — create

- GET /folders/{id} — get

- PUT /folders/{id} — update

- DELETE /folders/{id} — delete

**Grammar**

- POST /grammar/check — run grammar check for a revision (background )

- GET /grammar/checks/{revision_id} — list grammar checks

- POST /grammar/apply-fixes/{revision_id} — apply suggested fixes to a revision

**Auth**

- POST /auth/register

- POST /auth/login — returns access + refresh tokens

- POST /auth/refresh — refresh access token