"""Seed the SwipeHire database with the clearly labeled sample job dataset.

Usage (from repository root, with backend venv activated and DATABASE_URL set):
    python scripts/seed_jobs.py
"""

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.database.session import SessionLocal  # noqa: E402
from app.services.job_ingestion import JsonDatasetAdapter, ingest_from_adapter  # noqa: E402


def main() -> None:
    if SessionLocal is None:
        raise SystemExit(
            "DATABASE_URL is not configured. Set DATABASE_URL in backend/.env first."
        )

    dataset_path = BACKEND_DIR / "app" / "data" / "sample_jobs.json"
    adapter = JsonDatasetAdapter(dataset_path)

    with SessionLocal() as db:
        result = ingest_from_adapter(db, adapter)
        print(result.to_dict())


if __name__ == "__main__":
    main()
