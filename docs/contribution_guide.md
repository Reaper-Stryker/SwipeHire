# SwipeHire Contribution Guide

Welcome to the SwipeHire team! Follow this workflow so all 6 developers can collaborate smoothly without breaking `main`.

## 1. Clone the Repository

```bash
git clone https://github.com/Reaper-Stryker/SwipeHire.git
cd SwipeHire
```

## 2. Branch Structure (Person-Based Branches)

SwipeHire uses **person-based branches** instead of feature-based branch names:

```text
main
├── surya
├── member2-name
├── member3-name
├── member4-name
├── member5-name
└── member6-name
```

- **`main`** is the primary, protected integration branch. **Never push directly to `main`.**
- Each developer creates and works primarily on their own personal branch named after them (e.g., `surya`, `ananya`, `rohan`).

## 3. Creating Your Personal Branch

Always start from the latest `main`:

```bash
git clone https://github.com/Reaper-Stryker/SwipeHire.git
cd SwipeHire

git switch main
git pull origin main

git switch -c your-name
git push -u origin your-name
```

## 4. Synchronizing Your Branch with `main`

Pull updates from `main` regularly to avoid large merge conflicts:

```bash
git switch your-name
git fetch origin
git merge origin/main
```

## 5. Commit Message Conventions

Use clear, concise **Conventional Commits**:

```text
<type>(<scope>): <short summary>
```

Examples:
- `feat(frontend): add swipe card layout`
- `feat(backend): implement register endpoint`
- `feat(db): add initial alembic migration`
- `feat(ai): add pdf text extraction helper`
- `fix(api): handle missing database url gracefully`
- `docs(contracts): update swipe response payload`

## 6. Submitting a Pull Request (PR)

1. Verify your changes locally:
   - Backend: `pytest -v` (inside `backend/` with venv active)
   - Frontend: `npm test` and `npm run build` (inside `frontend/`)
2. Push your personal branch:
   ```bash
   git push origin your-name
   ```
3. Open a Pull Request targeting **`main`** on GitHub.
4. Include:
   - What changed and why
   - How to test it
   - Any changes to `.env.example`, `docs/api_contracts.md`, or `docs/database_schema.md`
5. Ensure GitHub Actions CI passes and at least **1 team member** reviews before merging.

## 7. Team Rules

- **No direct pushes to `main`.**
- Every member works primarily on their own personal branch.
- Pull Requests must be reviewed and tests/CI must pass before merging.
- Shared database schema and API contract changes must be communicated and agreed upon before merging.
- Avoid editing another member's module unnecessarily.
- Never commit `.env` files, API keys, passwords, JWT secrets, or uploaded PDF resumes.
