# SwipeHire Scripts

Shared helper scripts for local development and data tooling will live here.

Planned scripts:
- `seed_db.py` — Populate sample job sources and mock jobs for local development (after PostgreSQL is configured).
- `sync_jobs.py` — Manual runner for testing permitted job source aggregation pipelines.

Keep scripts idempotent and always load credentials from environment variables.
