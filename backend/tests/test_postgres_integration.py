"""Opt-in PostgreSQL integration tests.

Skipped automatically unless ``TEST_DATABASE_URL`` points to a disposable
PostgreSQL database (for example, Docker Compose ``swipehire-postgres``).

Usage (PowerShell):
    $env:TEST_DATABASE_URL = "postgresql+psycopg://swipehire:swipehire_dev_password@localhost:5432/swipehire"
    pytest tests/test_postgres_integration.py -v
"""

import os
from pathlib import Path
import subprocess
import sys

import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401
from app.database.session import normalize_database_url
from app.models.job import Job
from app.models.user import Resume, User
from app.repositories import job_repository
from app.services.job_ingestion import ManualJobAdapter, SourceConfig, ingest_from_adapter

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "").strip()
BACKEND_DIR = Path(__file__).resolve().parents[1]

pytestmark = pytest.mark.skipif(
    not TEST_DATABASE_URL.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")),
    reason="Set TEST_DATABASE_URL to a disposable PostgreSQL instance to run integration tests.",
)


@pytest.fixture(scope="module")
def pg_engine():
    url = normalize_database_url(TEST_DATABASE_URL)
    env = os.environ.copy()
    env["DATABASE_URL"] = url
    env.setdefault("APP_ENV", "testing")
    env.setdefault("JWT_SECRET_KEY", "postgres-integration-test-secret")

    up = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert up.returncode == 0, f"alembic upgrade head failed:\n{up.stdout}\n{up.stderr}"

    chk = subprocess.run(
        [sys.executable, "-m", "alembic", "check"],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert chk.returncode == 0, f"alembic check failed:\n{chk.stdout}\n{chk.stderr}"

    engine = create_engine(url, pool_pre_ping=True)
    try:
        yield engine
    finally:
        engine.dispose()


def test_postgres_schema_and_job_skill_query(pg_engine):
    tables = set(inspect(pg_engine).get_table_names())
    assert {
        "users",
        "user_profiles",
        "resumes",
        "job_sources",
        "jobs",
        "swipe_actions",
        "applications",
    }.issubset(tables)

    SessionLocal = sessionmaker(bind=pg_engine)
    source = SourceConfig(name="PG Integration Test Source", source_type="manual")
    adapter = ManualJobAdapter(
        source=source,
        jobs=[
            {
                "external_id": "pg-test-1",
                "title": "PG Python Engineer",
                "company": "TestCorp",
                "location": "Remote",
                "job_type": "full_time",
                "work_mode": "remote",
                "required_skills": ["Python", "PostgreSQL"],
                "apply_url": "https://example.com/pg/1",
            },
            {
                "external_id": "pg-test-2",
                "title": "PG React Intern",
                "company": "TestCorp",
                "location": "Remote",
                "job_type": "internship",
                "work_mode": "remote",
                "required_skills": ["React", "TypeScript"],
                "apply_url": "https://example.com/pg/2",
            },
        ],
    )

    with SessionLocal() as db:
        first = ingest_from_adapter(db, adapter)
        assert first.status in {"success", "partial"}
        second = ingest_from_adapter(db, adapter)
        assert second.created == 0

        items, total, total_pages = job_repository.list_jobs(
            db,
            skill="python",
            work_mode="remote",
            sort="title",
            page=1,
            limit=10,
        )
        assert total >= 1
        assert total_pages >= 1
        assert any(j.external_id == "pg-test-1" for j in items)


def test_postgres_transaction_rollback_and_resume_metadata(pg_engine):
    SessionLocal = sessionmaker(bind=pg_engine)
    with SessionLocal() as db:
        user = User(
            email="pg_rollback_test@example.com",
            hashed_password="hashed-value",
            full_name="PG Tester",
        )
        db.add(user)
        db.flush()
        db.add(
            Resume(
                user_id=user.id,
                file_name="pg.pdf",
                storage_path="uploads/pg.pdf",
                file_size_bytes=512,
                parsed_skills=["Python"],
                parsed_data={"extraction_method": "rule_based", "is_ai_extracted": False},
            )
        )
        db.rollback()

    with SessionLocal() as db:
        assert (
            db.execute(select(User).where(User.email == "pg_rollback_test@example.com"))
            .scalar_one_or_none()
            is None
        )
