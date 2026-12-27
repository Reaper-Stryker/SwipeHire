# SwipeHire Contribution Guide

Welcome to the SwipeHire team! Follow this workflow so all 6 developers can collaborate smoothly without breaking `main`.

## 1. Clone the Repository

```bash
git clone <YOUR_REPO_URL>
cd SwipeHire
```

## 2. Branch Structure

| Branch | Purpose |
| --- | --- |
| `main` | Stable, reviewed integration branch. **Never push directly to `main`.** |
| `feature/frontend` | Frontend UI, layout, routing, swipe interface |
| `feature/backend` | FastAPI endpoints, JWT auth, services |
| `feature/database` | SQLAlchemy models, Alembic migrations, schema updates |
| `feature/job-aggregation` | External job source ingestion & normalization |
| `feature/ai-matching` | Resume parsing, preprocessing & ML matching engine |
| `feature/tracker` | Swipe persistence & application tracker features |

## 3. Creating a Feature Branch

Always start from an up-to-date `main`:

```bash
git checkout main
git pull origin main
git checkout -b feature/<module-name>
```

For smaller tasks inside a module, you can use sub-names like:
- `feature/frontend-discover-page`
- `feature/backend-jwt-auth`
- `feature/ai-resume-parser`
- `fix/backend-cors-config`
- `docs/update-api-contracts`

## 4. Commit Message Conventions

Use clear, concise **Conventional Commits**:

```text
<type>(<scope>): <short summary>
```

Examples:
- `feat(frontend): add swipe card layout placeholder`
- `feat(backend): implement register endpoint`
- `feat(db): add initial alembic migration`
- `feat(ai): add pdf text extraction helper`
- `fix(api): handle missing database url gracefully`
- `docs(contracts): add swipe response payload`

## 5. Creating a Pull Request (PR)

1. Verify your changes locally:
   - Frontend: `npm run build` (no errors)
   - Backend: `uvicorn app.main:app --reload` starts cleanly and `/api/v1/health` works
2. Push your branch:
   ```bash
   git push -u origin feature/<module-name>
   ```
3. Open a Pull Request targeting `main` on GitHub.
4. Include:
   - What changed and why
   - How to test it
   - Any changes to `.env.example`, `docs/api_contracts.md`, or `docs/database_schema.md`
5. Request at least **1 team member** to review before merging.

## 6. Rules to Remember

- Never commit `.env` files, API keys, passwords, tokens, or uploaded PDF resumes.
- Don't modify another developer's module unnecessarily—coordinate in the team chat or PR first.
- Keep PRs small and focused.
