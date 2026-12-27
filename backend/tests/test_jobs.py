from datetime import datetime, timedelta, timezone
from pathlib import Path
import uuid

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.job import Job, JobSource
from app.models.user import User
from app.services.job_ingestion import (
    JsonDatasetAdapter,
    ManualJobAdapter,
    RssFeedAdapter,
    SourceConfig,
    ingest_from_adapter,
    ingest_multiple,
)


@pytest.fixture()
def jobs_env(tmp_path):
    db_file = tmp_path / "jobs_test.sqlite3"
    engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def _create_user_and_token(client: TestClient, SessionLocal, email: str, *, is_admin: bool = False) -> dict:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": "StrongPassword123!",
        },
    )
    assert res.status_code == 201
    token = res.json()["data"]["access_token"]
    if is_admin:
        with SessionLocal() as db:
            user = db.execute(select(User).where(User.email == email.lower())).scalar_one()
            user.is_admin = True
            db.commit()
    return {"Authorization": f"Bearer {token}"}


def test_import_requires_admin(jobs_env):
    client, SessionLocal = jobs_env
    payload = {
        "source_name": "Manual Test",
        "source_type": "manual",
        "jobs": [
            {
                "external_id": "m1",
                "title": "Intern",
                "company": "Acme",
                "apply_url": "https://example.com/1",
            }
        ],
    }
    # Unauthenticated -> 401
    assert client.post("/api/v1/jobs/import", json=payload).status_code == 401

    # Non-admin user -> 403
    user_headers = _create_user_and_token(client, SessionLocal, "regular@example.com", is_admin=False)
    assert (
        client.post("/api/v1/jobs/import", headers=user_headers, json=payload).status_code
        == 403
    )

    # Admin user -> 200
    admin_headers = _create_user_and_token(client, SessionLocal, "admin@example.com", is_admin=True)
    ok = client.post("/api/v1/jobs/import", headers=admin_headers, json=payload)
    assert ok.status_code == 200
    assert ok.json()["data"]["created"] == 1


def test_import_valid_invalid_duplicate_and_update(jobs_env):
    client, SessionLocal = jobs_env
    admin_headers = _create_user_and_token(client, SessionLocal, "admin@example.com", is_admin=True)

    # Batch with 2 valid jobs + 1 invalid (missing apply_url)
    batch1 = {
        "source_name": "Partner Feed",
        "source_type": "manual",
        "attribution_text": "Provided by Partner Feed (sample)",
        "jobs": [
            {
                "external_id": "ext-1",
                "title": "Backend Intern",
                "company": "Nova Tech",
                "location": "Remote",
                "job_type": "Internship",
                "work_mode": "Remote",
                "experience_level": "internship",
                "required_skills": ["Python", "FastAPI", "python"],
                "apply_url": "https://example.com/jobs/ext-1",
            },
            {
                "external_id": "ext-2",
                "title": "Data Analyst",
                "company": "DataCorp",
                "location": "Bengaluru",
                "job_type": "Full-Time",
                "apply_url": "https://example.com/jobs/ext-2",
            },
            {
                "external_id": "bad-1",
                "title": "Broken Listing",
                "company": "Oops Corp",
            },
        ],
    }
    r1 = client.post("/api/v1/jobs/import", headers=admin_headers, json=batch1)
    assert r1.status_code == 200
    d1 = r1.json()["data"]
    assert d1["created"] == 2
    assert d1["invalid"] == 1
    assert d1["status"] == "partial"

    # Re-importing exact same valid jobs should skip (idempotent)
    batch2 = {
        "source_name": "Partner Feed",
        "source_type": "manual",
        "jobs": batch1["jobs"][:2],
    }
    r2 = client.post("/api/v1/jobs/import", headers=admin_headers, json=batch2)
    assert r2.status_code == 200
    assert r2.json()["data"]["created"] == 0
    assert r2.json()["data"]["skipped"] == 2
    assert r2.json()["data"]["status"] == "success"

    # Updating ext-1 title should update existing row (no duplicate)
    batch3 = {
        "source_name": "Partner Feed",
        "source_type": "manual",
        "jobs": [
            {
                **batch1["jobs"][0],
                "title": "Senior Backend Intern",
            }
        ],
    }
    r3 = client.post("/api/v1/jobs/import", headers=admin_headers, json=batch3)
    assert r3.status_code == 200
    assert r3.json()["data"]["updated"] == 1
    assert r3.json()["data"]["created"] == 0

    listing = client.get("/api/v1/jobs").json()["data"]
    assert listing["total"] == 2
    titles = {j["title"] for j in listing["items"]}
    assert "Senior Backend Intern" in titles
    # Attribution preserved
    first = next(j for j in listing["items"] if j["external_id"] == "ext-1")
    assert first["attribution_text"] == "Provided by Partner Feed (sample)"
    assert first["required_skills"] == ["Python", "FastAPI"]


def test_expired_and_inactive_jobs_hidden_from_public_discovery(jobs_env):
    client, SessionLocal = jobs_env
    admin_headers = _create_user_and_token(client, SessionLocal, "admin@example.com", is_admin=True)
    past = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    future = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()

    payload = {
        "source_name": "Lifecycle Source",
        "source_type": "manual",
        "jobs": [
            {
                "external_id": "active-1",
                "title": "Active Role",
                "company": "Good Co",
                "apply_url": "https://example.com/active",
                "expires_at": future,
            },
            {
                "external_id": "expired-1",
                "title": "Expired Role",
                "company": "Old Co",
                "apply_url": "https://example.com/expired",
                "expires_at": past,
            },
            {
                "external_id": "inactive-1",
                "title": "Closed Role",
                "company": "Closed Co",
                "apply_url": "https://example.com/closed",
                "is_active": False,
            },
        ],
    }
    res = client.post("/api/v1/jobs/import", headers=admin_headers, json=payload)
    assert res.status_code == 200

    public_list = client.get("/api/v1/jobs").json()["data"]
    assert public_list["total"] == 1
    assert public_list["items"][0]["external_id"] == "active-1"

    # Historical records remain in DB (not deleted)
    with SessionLocal() as db:
        all_rows = db.execute(select(Job)).scalars().all()
        assert len(all_rows) == 3

        expired_job = next(j for j in all_rows if j.external_id == "expired-1")
        assert expired_job.is_active is False

    # Detail endpoint returns 404 for inactive/expired and random UUID
    assert client.get(f"/api/v1/jobs/{expired_job.id}").status_code == 404
    assert client.get(f"/api/v1/jobs/{uuid.uuid4()}").status_code == 404


def test_sample_dataset_filters_search_and_pagination(jobs_env):
    client, SessionLocal = jobs_env
    dataset_path = Path(__file__).resolve().parents[1] / "app" / "data" / "sample_jobs.json"
    adapter = JsonDatasetAdapter(dataset_path)

    with SessionLocal() as db:
        result = ingest_from_adapter(db, adapter)
        assert result.status == "success"
        assert result.created == 12

    # Pagination
    p1 = client.get("/api/v1/jobs?page=1&limit=5").json()["data"]
    assert p1["total"] == 12
    assert len(p1["items"]) == 5
    assert p1["total_pages"] == 3

    # Search
    sec = client.get("/api/v1/jobs?search=cybersecurity").json()["data"]
    assert sec["total"] >= 1
    assert any("Cybersecurity" in j["title"] for j in sec["items"])

    # Filters
    intern_remote = client.get(
        "/api/v1/jobs?job_type=internship&work_mode=remote&skill=Python"
    ).json()["data"]
    assert intern_remote["total"] >= 1
    assert all(j["job_type"] == "internship" and j["work_mode"] == "remote" for j in intern_remote["items"])

    # Filter options & sources endpoints
    filters = client.get("/api/v1/jobs/filters").json()["data"]
    assert "internship" in filters["job_types"]
    assert "remote" in filters["work_modes"]
    assert "Python" in filters["skills"]

    sources = client.get("/api/v1/jobs/sources").json()["data"]
    assert len(sources) == 1
    assert sources[0]["name"] == "SwipeHire Sample Dataset"
    assert sources[0]["last_sync_status"] == "success"


class _FailingAdapter(ManualJobAdapter):
    def fetch_jobs(self):
        raise RuntimeError("Upstream feed unavailable")


def test_adapter_failure_isolated_and_rss_permission_checked(jobs_env):
    _, SessionLocal = jobs_env
    failing = _FailingAdapter(
        source=SourceConfig(name="Broken Source", source_type="api"),
        jobs=[],
    )
    rss_xml = """
    <rss version="2.0"><channel>
      <item>
        <title>Acme Labs - Python Intern</title>
        <link>https://example.com/rss/1</link>
        <guid>rss-1</guid>
        <category>internship</category>
        <description>Permitted RSS listing</description>
      </item>
    </channel></rss>
    """
    denied_rss = RssFeedAdapter(
        source=SourceConfig(name="No Permission RSS", source_type="rss"),
        xml_content=rss_xml,
        reuse_permitted=False,
    )
    allowed_rss = RssFeedAdapter(
        source=SourceConfig(
            name="Permitted RSS",
            source_type="rss",
            attribution_text="CC-BY feed",
        ),
        xml_content=rss_xml,
        reuse_permitted=True,
    )

    with SessionLocal() as db:
        results, totals = ingest_multiple(db, [failing, denied_rss, allowed_rss])
        assert results[0].status == "failed"
        assert results[1].status == "failed"
        assert results[2].status == "success"
        assert totals["created"] == 1

        src = db.execute(
            select(JobSource).where(JobSource.name == "Broken Source")
        ).scalar_one()
        assert src.last_sync_status == "failed"
        assert "unavailable" in (src.last_sync_error or "")
