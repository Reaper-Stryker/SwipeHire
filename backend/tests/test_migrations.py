import os
from pathlib import Path
import subprocess
import sys

from sqlalchemy import create_engine, inspect

BACKEND_DIR = Path(__file__).resolve().parents[1]
EXPECTED_TABLES = {
    "users",
    "user_profiles",
    "resumes",
    "job_sources",
    "jobs",
    "swipe_actions",
    "applications",
}


def _run_alembic(args: list[str], db_url: str) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["DATABASE_URL"] = db_url
    env.setdefault("APP_ENV", "testing")
    env.setdefault("JWT_SECRET_KEY", "test-secret-for-alembic-migration-check")
    return subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_alembic_initial_migration_round_trip(tmp_path):
    """Verify initial migration upgrades, matches models, and downgrades cleanly.

    NOTE: Runs against an isolated temporary SQLite database so CI and developers
    without Docker can verify migration integrity. PostgreSQL-specific execution
    must still be verified against a live PostgreSQL instance.
    """
    db_file = tmp_path / "migration_test.sqlite3"
    db_url = f"sqlite:///{db_file.as_posix()}"

    # 1. Upgrade fresh DB to head
    up = _run_alembic(["upgrade", "head"], db_url)
    assert up.returncode == 0, f"upgrade head failed:\n{up.stdout}\n{up.stderr}"

    engine = create_engine(db_url)
    try:
        tables = set(inspect(engine).get_table_names())
        assert EXPECTED_TABLES.issubset(tables)
        assert "alembic_version" in tables

        job_unique = {
            c["name"] for c in inspect(engine).get_unique_constraints("jobs") if c["name"]
        }
        assert "uq_job_source_external_id" in job_unique
    finally:
        engine.dispose()

    # 2. Confirm zero schema drift vs SQLAlchemy models
    check = _run_alembic(["check"], db_url)
    assert check.returncode == 0, f"alembic check failed:\n{check.stdout}\n{check.stderr}"

    # 3. Downgrade cleanly to base
    down = _run_alembic(["downgrade", "base"], db_url)
    assert down.returncode == 0, f"downgrade base failed:\n{down.stdout}\n{down.stderr}"

    engine = create_engine(db_url)
    try:
        remaining = set(inspect(engine).get_table_names())
        assert EXPECTED_TABLES.isdisjoint(remaining)
    finally:
        engine.dispose()

    # 4. Re-upgrade to head to confirm idempotent re-application
    reup = _run_alembic(["upgrade", "head"], db_url)
    assert reup.returncode == 0, f"re-upgrade head failed:\n{reup.stdout}\n{reup.stderr}"
