from math import isfinite

from sqlalchemy.orm import Session

from ai_engine.matching import MatchingResult, match_job_with_skills
from app.models.job import Job
from app.models.user import User
from app.repositories.resume_repository import get_primary_by_user_id

PROFILE_YEARS = {
    "student": 0, "internship": 0, "fresher": 0, "entry_level": 0.5,
    "junior": 1, "mid": 3, "senior": 5,
}


def job_matcher(db: Session, current_user: User):
    """Load the user's evidence once for a recommendation batch or a saved score."""
    profile = current_user.profile
    resume = get_primary_by_user_id(db, current_user.id)
    parsed = resume.parsed_data if resume and isinstance(resume.parsed_data, dict) else {}
    skills = parsed.get("skills")
    if not isinstance(skills, list) or not skills:
        skills = resume.parsed_skills or [] if resume else []
    try:
        years = float(parsed.get("years_of_experience"))
        if not isfinite(years) or years < 0:
            years = None
    except (TypeError, ValueError, OverflowError):
        years = None

    level = (profile.experience_level or "").strip().lower() if profile else ""

    def score(job: Job) -> MatchingResult:
        return match_job_with_skills(
            resume_skills=[skill for skill in skills if isinstance(skill, str)],
            profile_skills=profile.skills or [] if profile else [],
            job_required_skills=job.required_skills or [],
            resume_years=years,
            user_years=PROFILE_YEARS.get(level),
            preferred_roles=profile.preferred_roles or [] if profile else [],
            preferred_locations=profile.preferred_locations or [] if profile else [],
            job_id=str(job.id),
            job_title=job.title,
            job_description=job.description,
            job_location=job.location,
            job_work_mode="remote" if job.is_remote else job.work_mode,
            job_experience_level=job.experience_level,
            job_education_requirements=None,
            resume_education=[],
        )

    return score


def match_score(db: Session, user: User, job: Job) -> float | None:
    result = job_matcher(db, user)(job)
    return result.match_score if result.applicable_weight_total else None
