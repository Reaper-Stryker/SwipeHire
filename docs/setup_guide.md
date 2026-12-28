# SwipeHire Setup Guide

Follow this guide to set up your local development environment from scratch.

## 1. Prerequisites

- **Git** 2.x+
- **Node.js** 18+ (includes `npm`)
- **Python** 3.11+ (3.11 or 3.12 recommended for `spacy`, `pymupdf`, and `scikit-learn` prebuilt wheels)
- **VS Code** (recommended)
- **Postman** (for testing API endpoints)
- **PostgreSQL** local server or a **Supabase** free-tier project (needed once database features are built)

## 2. Clone the Repository

```bash
git clone <YOUR_REPO_URL>
cd SwipeHire
```

## 3. Frontend Setup

```bash
cd frontend
Copy-Item .env.example .env    # On macOS/Linux: cp .env.example .env
npm install
npm run dev
```

Verify the frontend opens at `http://localhost:5173`.

## 4. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source venv/bin/activate
```

Install dependencies and copy environment config:

```bash
pip install -r requirements.txt
Copy-Item .env.example .env    # On macOS/Linux: cp .env.example .env
```

Start the development server:

```bash
uvicorn app.main:app --reload
```

Verify:
- `http://localhost:8000/api/v1/health` returns JSON status
- `http://localhost:8000/docs` loads Swagger UI

## 5. Local PostgreSQL with Docker (Optional)

You can run the frontend and backend locally without Docker. When you are ready to work on database-backed features, start PostgreSQL using [docker-compose.yml](../docker-compose.yml):

```powershell
# Windows PowerShell (from repository root)
docker compose up -d postgres
docker compose ps
```

```bash
# macOS / Linux (from repository root)
docker compose up -d postgres
docker compose ps
```

Then set `DATABASE_URL` in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire
```

To apply the committed initial migration (`76e7130dadc5`) and verify schema consistency during normal development or against a shared database:

```powershell
# Windows PowerShell
cd backend
.\venv\Scripts\Activate.ps1
$env:DATABASE_URL = "postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire"
alembic upgrade head
alembic check
```

```bash
# macOS / Linux
cd backend
source venv/bin/activate
export DATABASE_URL="postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire"
alembic upgrade head
alembic check
```

> **Note:** Initial migration `76e7130dadc5_initial_schema.py` is already committed and verified against SQLite (`upgrade head`, `check`, `downgrade base`, and re-`upgrade head`). Every team member should apply it with `alembic upgrade head` rather than regenerating the initial migration.

### Destructive migration round-trip testing — disposable databases only

> **WARNING:** Never run `alembic downgrade base` against a shared, staging, or production database (including a shared Supabase database). It drops all application tables and will permanently destroy data.

Only when testing against a **fresh, disposable local database**:

```powershell
# Windows PowerShell (disposable local DB only)
alembic downgrade base
alembic upgrade head
```

```bash
# macOS / Linux (disposable local DB only)
alembic downgrade base
alembic upgrade head
```

To stop the database while keeping data persisted in the `swipehire_pgdata` volume:

```bash
docker compose down
```

*(Use `docker compose down -v` only if you intentionally want to wipe local database data.)*

## 6. Running Tests

```powershell
# Backend (Windows PowerShell)
cd backend
.\venv\Scripts\pytest.exe -v

# Frontend (Windows PowerShell / macOS / Linux)
cd frontend
npm test
npm run build
```

```bash
# Backend (macOS / Linux)
cd backend
source venv/bin/activate
pytest -v
```

## 7. Promoting an Administrator Account (Safe Bootstrap)

Public registration never grants administrator privileges. To promote an existing registered user to admin (needed for `POST /api/v1/jobs/import` and `GET /api/v1/jobs/sources/diagnostics`):

```powershell
# Windows PowerShell
cd backend
.\venv\Scripts\Activate.ps1
python -m app.cli promote-admin user@example.com
```

```bash
# macOS / Linux
cd backend
source venv/bin/activate
python -m app.cli promote-admin user@example.com
```

The command is idempotent and fails clearly if the user does not exist.

## 8. Running PostgreSQL Integration Tests (Opt-In)

Unit tests run against temporary SQLite databases so they do not require Docker. To run the PostgreSQL integration suite against a **disposable** PostgreSQL database:

```powershell
# Windows PowerShell
cd backend
.\venv\Scripts\Activate.ps1
$env:TEST_DATABASE_URL = "postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire"
pytest tests/test_postgres_integration.py -v
```

```bash
# macOS / Linux
cd backend
source venv/bin/activate
TEST_DATABASE_URL="postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire" pytest tests/test_postgres_integration.py -v
```

## 9. Features Requiring a Database Connection

The skeleton backend starts without a database connection so everyone can develop right away. The following features will require a valid `DATABASE_URL` in `backend/.env` once implemented:

- User registration & login persistence (`/api/v1/auth/*`)
- User profile read/write (`/api/v1/users/me`)
- Job storage & listing (`/api/v1/jobs/*`)
- Resume metadata storage (`/api/v1/resume/upload`)
- Swipe history & recommendations exclusion (`/api/v1/swipes`, `/api/v1/matching/recommendations`)
- Application tracking (`/api/v1/applications`)
- Running Alembic migrations (`alembic upgrade head`)

## 8. AI/ML Environment (Optional for Non-AI Devs)

See [../ai_engine/README.md](../ai_engine/README.md) for instructions on installing AI/ML packages (`scikit-learn`, `spacy`, `pymupdf`) separately when working on the AI engine.

## 9. Common Troubleshooting

| Issue | Fix |
| --- | --- |
| `DATABASE_URL` password contains `@`, `#`, `:`, `/`, or `?` | URL-encode special characters in the password (e.g., `@` → `%40`). Alembic `env.py` already escapes `%` for ConfigParser. |
| `JWT_SECRET_KEY must be set to a strong secret` | In non-local environments, generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"` and set it in `.env` or deployment env vars. |
| `ModuleNotFoundError: No module named 'app'` | Run `pytest` inside `backend/` with `venv` activated (`backend/pyproject.toml` configures `pythonpath`). |
| `docker compose` command not found | Install Docker Desktop, or point `DATABASE_URL` in `backend/.env` to a local PostgreSQL or Supabase instance. |
| `spacy` / `PyMuPDF` fails to install on Python 3.15+ | Use Python `3.11` or `3.12` inside `ai_engine/venv` for prebuilt wheels. |
