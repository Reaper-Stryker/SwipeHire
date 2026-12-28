from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
import pymupdf
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401
from app.cli import main as cli_main, promote_admin
from app.config import settings
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.job import JobSource
from app.models.user import Resume, User
from app.services.job_ingestion import ManualJobAdapter, SourceConfig, ingest_from_adapter


def _make_pdf_bytes(lines: list[str]) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    y = 72
    for line in lines:
        page.insert_text((72, y), line, fontsize=11)
        y += 18
    data = doc.tobytes()
    doc.close()
    return data


@pytest.fixture()
def hardening_env(tmp_path, monkeypatch):
    db_file = tmp_path / "hardening_test.sqlite3"
    upload_dir = tmp_path / "uploads"
    monkeypatch.setattr(settings, "upload_dir", str(upload_dir))
    monkeypatch.setattr(settings, "max_resume_size_mb", 1)

    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    closed_sessions = []

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
            closed_sessions.append(True)

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal, upload_dir, closed_sessions
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _register_and_headers(
    client: TestClient,
    SessionLocal,
    email: str,
    *,
    is_admin: bool = False,
    extra_body: dict | None = None,
) -> dict:
    payload = {
        "full_name": "Test User",
        "email": email,
        "password": "StrongPassword123!",
        **(extra_body or {}),
    }
    res = client.post("/api/v1/auth/register", json=payload)
    assert res.status_code == 201
    token = res.json()["data"]["access_token"]
    if is_admin:
        with SessionLocal() as db:
            promote_admin(db, email)
    return {"Authorization": f"Bearer {token}"}


def test_standard_di_session_cleanup_and_jwt_before_db(hardening_env):
    client, SessionLocal, _, closed_sessions = hardening_env
    # Missing token returns 401 without opening a DB session
    before = len(closed_sessions)
    assert client.get("/api/v1/users/me").status_code == 401
    assert len(closed_sessions) == before

    # Valid token uses Depends(get_db) and closes the session afterward
    headers = _register_and_headers(client, SessionLocal, "cleanup@example.com")
    before = len(closed_sessions)
    res = client.get("/api/v1/users/me", headers=headers)
    assert res.status_code == 200
    assert len(closed_sessions) == before + 1


def test_public_register_cannot_grant_admin_and_cli_promotes_safely(hardening_env):
    client, SessionLocal, _, _ = hardening_env
    # Public register ignores any injected is_admin field
    _register_and_headers(
        client,
        SessionLocal,
        "wannabe@example.com",
        extra_body={"is_admin": True},
    )
    with SessionLocal() as db:
        user = db.execute(
            select(User).where(User.email == "wannabe@example.com")
        ).scalar_one()
        assert user.is_admin is False

        # Nonexistent email fails clearly
        ok, msg = promote_admin(db, "nobody@example.com")
        assert ok is False
        assert "No registered user" in msg

        # First promotion succeeds
        ok, msg = promote_admin(db, "WANNABE@example.com")
        assert ok is True
        assert "Promoted" in msg
        db.refresh(user)
        assert user.is_admin is True

        # Second promotion is idempotent
        ok, msg = promote_admin(db, "wannabe@example.com")
        assert ok is True
        assert "already an administrator" in msg


def test_cli_promote_admin_missing_db_returns_nonzero(monkeypatch):
    import app.cli as cli_module

    monkeypatch.setattr(cli_module, "SessionLocal", None)
    assert cli_main(["promote-admin", "user@example.com"]) == 1


def test_public_sources_hide_internal_errors_and_admin_diagnostics_protected(hardening_env):
    client, SessionLocal, _, _ = hardening_env

    class _BoomAdapter(ManualJobAdapter):
        def fetch_jobs(self):
            raise RuntimeError("SECRET_INTERNAL_TOKEN=xyz upstream timeout")

    with SessionLocal() as db:
        ingest_from_adapter(
            db,
            _BoomAdapter(source=SourceConfig(name="Flaky API", source_type="api"), jobs=[]),
        )

    # Public endpoint omits raw exception details
    pub = client.get("/api/v1/jobs/sources")
    assert pub.status_code == 200
    items = pub.json()["data"]
    assert len(items) == 1
    assert items[0]["name"] == "Flaky API"
    assert items[0]["last_sync_status"] == "failed"
    assert "last_sync_error" not in items[0]
    assert "SECRET_INTERNAL_TOKEN" not in pub.text

    # Unauthenticated -> 401
    assert client.get("/api/v1/jobs/sources/diagnostics").status_code == 401

    # Non-admin -> 403
    user_headers = _register_and_headers(client, SessionLocal, "member@example.com")
    assert (
        client.get("/api/v1/jobs/sources/diagnostics", headers=user_headers).status_code
        == 403
    )

    # Admin -> 200 with diagnostics
    admin_headers = _register_and_headers(
        client, SessionLocal, "admin@example.com", is_admin=True
    )
    diag = client.get("/api/v1/jobs/sources/diagnostics", headers=admin_headers)
    assert diag.status_code == 200
    assert "SECRET_INTERNAL_TOKEN" in diag.json()["data"][0]["last_sync_error"]


def test_resume_db_failure_cleans_new_file_and_keeps_old_resume(hardening_env):
    client, SessionLocal, upload_dir, _ = hardening_env
    headers = _register_and_headers(client, SessionLocal, "resilient@example.com")

    pdf_v1 = _make_pdf_bytes(["Alex Rivera", "Skills", "Python, SQL"])
    r1 = client.post(
        "/api/v1/resume/upload",
        headers=headers,
        files={"file": ("v1.pdf", pdf_v1, "application/pdf")},
    )
    assert r1.status_code == 201
    assert r1.json()["data"]["extraction_method"] == "rule_based"
    assert r1.json()["data"]["is_ai_extracted"] is False
    original_files = list(Path(upload_dir).glob("*.pdf"))
    assert len(original_files) == 1
    original_file = original_files[0]

    # Simulate DB persistence failure during replacement
    pdf_v2 = _make_pdf_bytes(["Alex Rivera", "Skills", "React, Docker"])
    with patch(
        "app.repositories.resume_repository.create_or_replace_primary",
        side_effect=RuntimeError("Simulated DB commit failure"),
    ):
        with pytest.raises(RuntimeError, match="Simulated DB commit failure"):
            client.post(
                "/api/v1/resume/upload",
                headers=headers,
                files={"file": ("v2.pdf", pdf_v2, "application/pdf")},
            )

    # New file must be cleaned up AND old file must still exist
    remaining_files = list(Path(upload_dir).glob("*.pdf"))
    assert remaining_files == [original_file]
    assert original_file.exists()

    # Original DB record remains intact
    with SessionLocal() as db:
        resumes = db.execute(select(Resume)).scalars().all()
        assert len(resumes) == 1
        assert resumes[0].file_name == "v1.pdf"


def test_db_level_job_pagination_sorting_and_multi_filters(hardening_env):
    client, SessionLocal, _, _ = hardening_env
    admin_headers = _register_and_headers(
        client, SessionLocal, "admin2@example.com", is_admin=True
    )
    now = datetime.now(timezone.utc)
    jobs = [
        {
            "external_id": f"j-{i}",
            "title": title,
            "company": company,
            "location": loc,
            "job_type": jt,
            "work_mode": wm,
            "experience_level": exp,
            "required_skills": skills,
            "apply_url": f"https://example.com/j/{i}",
            "posted_at": (now - timedelta(days=i)).isoformat(),
        }
        for i, (title, company, loc, jt, wm, exp, skills) in enumerate(
            [
                ("Alpha Engineer", "Zeta", "Remote", "full_time", "remote", "junior", ["Python", "SQL"]),
                ("Beta Intern", "Alpha", "Remote", "internship", "remote", "internship", ["Python", "FastAPI"]),
                ("Gamma Analyst", "MidCo", "Bengaluru", "full_time", "hybrid", "entry_level", ["SQL", "Pandas"]),
                ("Delta Intern", "Beta", "Remote", "internship", "remote", "internship", ["React", "JavaScript"]),
                ("Epsilon Engineer", "Omega", "Mumbai", "full_time", "onsite", "mid", ["Python", "Docker"]),
            ]
        )
    ]
    res = client.post(
        "/api/v1/jobs/import",
        headers=admin_headers,
        json={"source_name": "Query Test", "source_type": "manual", "jobs": jobs},
    )
    assert res.status_code == 200

    # Pagination boundaries
    p1 = client.get("/api/v1/jobs?page=1&limit=2&sort=title").json()["data"]
    assert p1["total"] == 5
    assert p1["total_pages"] == 3
    assert [j["title"] for j in p1["items"]] == ["Alpha Engineer", "Beta Intern"]

    p3 = client.get("/api/v1/jobs?page=3&limit=2&sort=title").json()["data"]
    assert len(p3["items"]) == 1
    assert p3["items"][0]["title"] == "Gamma Analyst"

    # Case-insensitive JSON skill filter + multi-filter
    combo = client.get(
        "/api/v1/jobs?skill=python&work_mode=remote&job_type=internship"
    ).json()["data"]
    assert combo["total"] == 1
    assert combo["items"][0]["title"] == "Beta Intern"

    # Empty result
    empty = client.get("/api/v1/jobs?skill=nonexistent-skill-xyz").json()["data"]
    assert empty["total"] == 0
    assert empty["total_pages"] == 1
    assert empty["items"] == []
