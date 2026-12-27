# SwipeHire

**AI-Powered Job and Internship Discovery Platform**

SwipeHire is a centralized job and internship discovery platform that aggregates opportunities from permitted sources and recommends relevant roles based on a user's resume, skills, qualifications, and preferences—delivered through a fast, Tinder-style swipe interface.

---

## 1. Project Introduction

Finding the right job or internship often means juggling dozens of job boards and manually filtering out irrelevant listings. SwipeHire simplifies this into a focused discovery loop:

- **Swipe right** to save / express interest in a job.
- **Swipe left** to skip / reject a job.
- **Open the original application link** directly when interested.
- **Track progress** across saved, applied, interviewing, and rejected applications from one dashboard.

## 2. Project Objectives

1. Centralize job and internship listings from multiple permitted APIs/sources.
2. Parse uploaded PDF resumes to extract skills, education, and experience signals.
3. Score and rank opportunities against each user's profile using AI/ML matching.
4. Provide an intuitive swipe-based discovery UI with a built-in application tracker.
5. Maintain a clean, modular monorepo so 6 developers can work independently without merge friction.

## 3. Features Planned

1. **User Authentication & Profiles** — Registration, login (JWT), and editable user preferences.
2. **Resume Upload & Parsing** — PDF text extraction and skill/keyword extraction.
3. **Job Aggregation** — Scheduled ingestion of jobs from permitted external sources.
4. **AI/ML Job Matching** — Compatibility scoring between user resumes/profiles and job descriptions.
5. **Swipe-Based Discovery** — Interactive card stack with swipe right (interested) and swipe left (reject).
6. **Application Tracker** — Track status from Saved → Applied → Interviewing → Offer / Rejected.

## 4. Technology Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | React.js, Vite, JavaScript, Tailwind CSS, React Router DOM, Axios, Framer Motion, Lucide React |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic, SQLAlchemy, Alembic, JWT (`PyJWT`) |
| **Database** | PostgreSQL (Supabase-compatible), SQLAlchemy ORM |
| **AI/ML** | Scikit-learn, spaCy, PyMuPDF (`fitz`) |
| **Tooling** | Git & GitHub, Postman, VS Code |

## 5. Repository Structure

```text
SwipeHire/
├── frontend/                  # React + Vite + Tailwind CSS app
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── layout/
│   │   │   └── ui/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── pages/
│   │   │   ├── auth/
│   │   │   ├── dashboard/
│   │   │   ├── discover/
│   │   │   ├── profile/
│   │   │   └── tracker/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── backend/                   # FastAPI application
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── endpoints/     # auth, users, jobs, resume, matching, swipes, applications, health
│   │   │   └── router.py
│   │   ├── core/              # security, response helpers, exceptions
│   │   ├── database/          # SQLAlchemy engine, session, Base
│   │   ├── models/            # ORM models (User, UserProfile, Resume, Job, etc.)
│   │   ├── repositories/      # Database query layer
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic layer
│   │   ├── utils/
│   │   ├── config.py
│   │   └── main.py
│   ├── migrations/            # Alembic migration environment
│   ├── tests/
│   ├── alembic.ini
│   ├── .env.example
│   └── requirements.txt
│
├── ai_engine/                 # Independent AI/ML workspace
│   ├── job_matcher/
│   ├── models/
│   ├── preprocessing/
│   ├── resume_parser/
│   ├── tests/
│   ├── utils/
│   └── README.md
│
├── docs/                      # Shared architecture, contracts & guides
│   ├── api_contracts.md
│   ├── architecture.md
│   ├── contribution_guide.md
│   ├── database_schema.md
│   └── setup_guide.md
│
├── scripts/                   # Shared helper scripts (seed, dev helpers)
├── .gitignore
├── LICENSE
└── README.md
```

## 6. Prerequisites

- **Node.js** 18+ (LTS recommended) and `npm`
- **Python** 3.11+ (3.11 or 3.12 is strongly recommended for full AI/ML wheel compatibility with spaCy and PyMuPDF)
- **Git**
- **PostgreSQL** or a **Supabase** project (optional for initial skeleton startup—see Database section)

## 7. Quick Start / Installation

Clone the repository:

```bash
git clone https://github.com/Reaper-Stryker/SwipeHire.git
cd SwipeHire
```

## 8. Frontend Setup

```bash
cd frontend
cp .env.example .env      # PowerShell: Copy-Item .env.example .env
npm install
npm run dev
```

The frontend runs at `http://localhost:5173`.

## 9. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

- **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
- **Windows (CMD):** `venv\Scripts\activate.bat`
- **macOS / Linux:** `source venv/bin/activate`

Install dependencies and configure environment variables:

```bash
pip install -r requirements.txt
cp .env.example .env      # PowerShell: Copy-Item .env.example .env
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

- API base URL: `http://localhost:8000`
- Health check: `http://localhost:8000/api/v1/health`
- Interactive Swagger docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

> **Note:** The backend starts even if `DATABASE_URL` is not configured yet. Endpoints that require database access will return a clear `503 Service Unavailable` or configuration message until PostgreSQL/Supabase credentials are added to `backend/.env`.

## 10. Database Configuration

SwipeHire uses PostgreSQL via SQLAlchemy ORM (`psycopg` v3 driver) and supports both local Docker PostgreSQL and Supabase connection strings.

### Option A: Local PostgreSQL with Docker (Recommended)

Start PostgreSQL from the repository root:

```powershell
# Windows PowerShell / macOS / Linux
docker compose up -d postgres
```

Check status / stop the database:

```powershell
docker compose ps
docker compose down          # stops container, preserves data volume
```

Set `DATABASE_URL` in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire
```

### Option B: Supabase or Local PostgreSQL

Set `DATABASE_URL` in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:PASSWORD@HOST:5432/postgres
```

*(Urls starting with `postgres://` or `postgresql://` are automatically normalized to `postgresql+psycopg://`.)*

### Running Alembic Migrations

```powershell
# Windows PowerShell
cd backend
.\venv\Scripts\Activate.ps1
alembic revision --autogenerate -m "initial schema"   # only once when creating the first migration
alembic upgrade head
```

```bash
# macOS / Linux
cd backend
source venv/bin/activate
alembic upgrade head
```

> Frontend and backend remain runnable locally without Docker.

See [docs/database_schema.md](docs/database_schema.md) for the entity model and relationships.

## 10.1 Running Tests & CI

- **Backend tests:**
  ```powershell
  # Windows PowerShell
  cd backend; .\venv\Scripts\pytest.exe -v
  ```
  ```bash
  # macOS / Linux
  cd backend && source venv/bin/activate && pytest -v
  ```
- **Promote an administrator (CLI, idempotent):**
  ```powershell
  cd backend; .\venv\Scripts\python.exe -m app.cli promote-admin user@example.com
  ```
- **PostgreSQL integration tests (opt-in, disposable DB only):**
  ```powershell
  cd backend
  $env:TEST_DATABASE_URL = "postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire"
  .\venv\Scripts\pytest.exe tests/test_postgres_integration.py -v
  ```
- **Frontend tests & build:**
  ```bash
  cd frontend
  npm test
  npm run build
  ```

GitHub Actions workflows in `.github/workflows/` run frontend build/test and backend import/pytest checks automatically on pushes to all branches and PRs targeting `main`.

## 11. Running the Complete Project

Open two terminals from the repository root:

- **Terminal 1 (Backend):**
  ```bash
  cd backend
  .\venv\Scripts\Activate.ps1   # or source venv/bin/activate
  uvicorn app.main:app --reload
  ```
- **Terminal 2 (Frontend):**
  ```bash
  cd frontend
  npm run dev
  ```

## 12. API Documentation Location

- **Live Swagger UI:** `http://localhost:8000/docs`
- **Live ReDoc:** `http://localhost:8000/redoc`
- **Shared API Contracts:** [docs/api_contracts.md](docs/api_contracts.md)
- **System Architecture:** [docs/architecture.md](docs/architecture.md)
- **Database Schema:** [docs/database_schema.md](docs/database_schema.md)
- **Detailed Setup Guide:** [docs/setup_guide.md](docs/setup_guide.md)

## 13. Team Responsibilities (6 Developers)

Each developer works on their own **person-based branch** (see [docs/contribution_guide.md](docs/contribution_guide.md)).

| Member | Primary Area | Personal Branch | Main Directories |
| --- | --- | --- | --- |
| **Developer 1** | Frontend UI, layout, routing & swipe experience | `<member-name>` (e.g. `surya`) | `frontend/` |
| **Developer 2** | Core Backend API, Auth (JWT) & user endpoints | `<member-name>` | `backend/app/api/`, `backend/app/core/`, `backend/app/services/` |
| **Developer 3** | Database schema, SQLAlchemy models & Alembic migrations | `<member-name>` | `backend/app/models/`, `backend/app/database/`, `backend/migrations/` |
| **Developer 4** | Job aggregation pipelines & permitted source integrations | `<member-name>` | `backend/app/services/`, `backend/app/repositories/`, `scripts/` |
| **Developer 5** | AI/ML resume parsing, NLP preprocessing & job matching | `<member-name>` | `ai_engine/` |
| **Developer 6** | Application tracker, swipe persistence & dashboard stats | `<member-name>` | `frontend/src/pages/tracker/`, `backend/app/api/v1/endpoints/applications.py`, `backend/app/api/v1/endpoints/swipes.py` |

## 14. Team Contribution Guidelines

- Never push directly to `main`.
- Always pull the latest `main` before creating or rebasing a feature branch.
- Open a Pull Request for all changes and request at least one review.
- Keep `docs/api_contracts.md` and `docs/database_schema.md` updated whenever endpoints or models change.

Read the full guide in [docs/contribution_guide.md](docs/contribution_guide.md).
