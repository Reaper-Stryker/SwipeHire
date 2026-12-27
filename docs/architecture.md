# SwipeHire Architecture

This document gives all 6 developers a shared picture of how the SwipeHire modules fit together.

## High-Level System Flow

```mermaid
flowchart LR
    U["User (Browser)"] --> FE["Frontend (React + Vite + Tailwind)"]
    FE -->|"REST JSON + JWT"| API["Backend API (FastAPI)"]
    API --> SVC["Services Layer"]
    SVC --> REPO["Repositories Layer"]
    REPO --> DB[("PostgreSQL / Supabase")]
    SVC --> AI["AI Engine (Resume Parser + Matcher)"]
    SVC --> EXT["Permitted Job Sources"]
```

## Module Separation

### 1. `frontend/`
- Built with React, Vite, JavaScript, Tailwind CSS, React Router, Axios, Framer Motion, and Lucide React.
- Communicates with the backend strictly through `src/services/api.js` using `VITE_API_BASE_URL`.
- UI is organized into `components/common`, `components/layout`, `components/ui`, and feature-based `pages/`.

### 2. `backend/`
Follows a clean layered architecture:
- **`api/v1/endpoints/`**: HTTP route handlers, request validation, and response formatting.
- **`schemas/`**: Pydantic models defining request/response shapes (must match `docs/api_contracts.md`).
- **`services/`**: Business logic (orchestrates repositories, auth, AI engine calls).
- **`repositories/`**: SQLAlchemy queries isolated from route handlers.
- **`models/`**: SQLAlchemy ORM table definitions.
- **`database/`**: Engine, session factory, and declarative `Base`.
- **`core/`**: Configuration helpers, JWT security helpers, and standard API response/error helpers.

### 3. `ai_engine/`
- Intentionally decoupled from FastAPI so AI/ML developers can iterate and test independently.
- Exposes clear Python interfaces for:
  - `resume_parser/` — PDF text extraction & skill extraction
  - `preprocessing/` — Job description & resume text cleaning
  - `job_matcher/` — Similarity scoring & compatibility calculation
- Backend services will import or call these interfaces once implemented.

### 4. `docs/`
- Single source of truth for API contracts, database schema, setup steps, and team workflow.

## Design Principles

1. **Contract-first integration**: Frontend and backend agree on payloads in `docs/api_contracts.md` before coding features.
2. **Environment-based config**: No secrets or credentials in source code.
3. **Graceful startup**: Backend boots and serves `/docs` and `/api/v1/health` even before PostgreSQL credentials are provided.
4. **Minimal coupling**: Each team member owns a clear directory and avoids modifying unrelated modules.
