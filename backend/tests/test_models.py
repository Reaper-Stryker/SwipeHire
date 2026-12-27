from app import models  # noqa: F401
from app.database.base import Base


def test_all_seven_tables_registered():
    expected = {
        "users",
        "user_profiles",
        "resumes",
        "job_sources",
        "jobs",
        "swipe_actions",
        "applications",
    }
    assert expected.issubset(set(Base.metadata.tables.keys()))


def test_job_foundation_columns_and_constraints():
    jobs_table = Base.metadata.tables["jobs"]
    for col in (
        "external_id",
        "content_hash",
        "source_id",
        "source_name",
        "apply_url",
        "source_url",
        "is_active",
        "posted_at",
        "expires_at",
    ):
        assert col in jobs_table.columns, f"Missing column jobs.{col}"

    constraint_names = {c.name for c in jobs_table.constraints if c.name}
    assert "uq_job_source_external_id" in constraint_names

    job_sources_table = Base.metadata.tables["job_sources"]
    for col in ("name", "base_url", "source_type", "attribution_text", "is_active"):
        assert col in job_sources_table.columns, f"Missing column job_sources.{col}"


def test_interaction_unique_constraints():
    swipes_constraints = {
        c.name for c in Base.metadata.tables["swipe_actions"].constraints if c.name
    }
    apps_constraints = {
        c.name for c in Base.metadata.tables["applications"].constraints if c.name
    }
    assert "uq_swipe_user_job" in swipes_constraints
    assert "uq_application_user_job" in apps_constraints
