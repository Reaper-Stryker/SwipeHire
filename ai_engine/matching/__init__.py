"""Public entry points for deterministic job matching."""

from .scoring import (
    EducationMatchResult,
    ExperienceMatchResult,
    LocationMatchResult,
    MatchCategory,
    MatchingBreakdown,
    MatchingResult,
    RoleMatchResult,
    SkillMatchResult,
    calculate_weighted_score,
    compute_education_score as compute_education_match,
    compute_experience_score as compute_experience_match,
    compute_location_score as compute_location_match,
    compute_role_score as compute_role_match,
    generate_reasons,
    match_skills_from_sets,
)
from .skills import normalize_skill


def match_skills(resume_skills, profile_skills, job_required_skills):
    return match_skills_from_sets([*resume_skills, *profile_skills], job_required_skills)


def match_job_with_skills(
    resume_skills, profile_skills, job_required_skills, resume_years, user_years,
    preferred_roles, job_title, job_description, job_location, job_work_mode,
    job_education_requirements, resume_education, *, preferred_locations=(),
    job_experience_level=None, job_id="",
):
    results = (
        match_skills(resume_skills, profile_skills, job_required_skills),
        compute_experience_match(user_years, resume_years, job_experience_level),
        compute_role_match(preferred_roles, job_title, job_description),
        compute_location_match(preferred_locations, job_location, job_work_mode),
        compute_education_match(resume_education, None, job_education_requirements),
    )
    score, breakdown = calculate_weighted_score(*results)
    reasons = generate_reasons(*results)
    if not reasons:
        reasons = ["Add skills, experience or preferences to personalize this match."]
    category = MatchCategory.from_score(score) if breakdown.total_applicable_weight else "Not scored"
    return MatchingResult(job_id, score, category, breakdown, reasons)


def match_job(
    resume_skills, profile_skills, resume_years, user_years, preferred_roles,
    job_title, job_description, job_location, job_work_mode, job_education_requirements,
    resume_education, *, job_required_skills=(), **options,
):
    return match_job_with_skills(
        resume_skills, profile_skills, job_required_skills, resume_years, user_years,
        preferred_roles, job_title, job_description, job_location, job_work_mode,
        job_education_requirements, resume_education, **options,
    )
