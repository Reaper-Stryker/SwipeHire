import uuid
from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SwipeAction(Base):
    __tablename__ = "swipe_actions"
    __table_args__ = (
        UniqueConstraint("user_id", "job_id", name="uq_swipe_user_job"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    direction: Mapped[str] = mapped_column(String(16), nullable=False)  # 'left' | 'right'
    match_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="swipes")
    job: Mapped["Job"] = relationship(back_populates="swipes")


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("user_id", "job_id", name="uq_application_user_job"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(32), default="saved", nullable=False
    )  # saved | applied | interviewing | offer | rejected
    match_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    applied_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, onupdate=_utc_now, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="applications")
    job: Mapped["Job"] = relationship(back_populates="applications")


# Matching engine scoring functions
def compute_experience_score(user_years: Optional[float], resume_years: Optional[float], job_experience_level: Optional[str]) -> float:
    """Compute experience match score between user and job."""
    if not user_years and not resume_years:
        return 0.0
    # Simple scoring based on experience level matching
    score = 0.0
    if user_years and job_experience_level:
        if job_experience_level == "entry-level" and user_years < 2:
            score = 1.0
        elif job_experience_level == "mid-level" and 2 <= user_years < 5:
            score = 1.0
        elif job_experience_level == "senior-level" and user_years >= 5:
            score = 1.0
        elif job_experience_level == "any-level":
            score = 1.0
    if resume_years and job_experience_level:
        if job_experience_level == "entry-level" and resume_years < 2:
            score = max(score, 1.0)
        elif job_experience_level == "mid-level" and 2 <= resume_years < 5:
            score = max(score, 1.0)
        elif job_experience_level == "senior-level" and resume_years >= 5:
            score = max(score, 1.0)
        elif job_experience_level == "any-level":
            score = max(score, 1.0)
    return min(score, 1.0)


def compute_role_score(preferred_roles: List[str], job_title: str, job_description: str) -> float:
    """Compute role match score."""
    score = 0.0
    title_lower = job_title.lower() if job_title else ""
    desc_lower = job_description.lower() if job_description else ""
    for role in preferred_roles:
        role_lower = role.lower()
        if role_lower in title_lower or role_lower in desc_lower:
            score = max(score, 1.0)
    return min(score, 1.0)


def compute_location_score(preferred_locations: List[str], job_location: str, job_work_mode: str) -> float:
    """Compute location match score."""
    score = 0.0
    if preferred_locations and job_location:
        job_loc_lower = job_location.lower()
        for loc in preferred_locations:
            if loc.lower() in job_loc_lower:
                score = max(score, 1.0)
    if job_work_mode == "remote" and preferred_locations:
        score = max(score, 0.5)
    return min(score, 1.0)


def compute_education_score(resume_education: List[str], user_education: Optional[str], job_education_requirements: Optional[List[str]]) -> float:
    """Compute education match score."""
    score = 0.0
    if user_education and job_education_requirements:
        user_edu_lower = user_education.lower()
        for req in job_education_requirements:
            if req.lower() in user_edu_lower:
                score = max(score, 1.0)
    if resume_education and job_education_requirements:
        for edu in resume_education:
            edu_lower = edu.lower() if edu else ""
            for req in job_education_requirements:
                if req.lower() in edu_lower:
                    score = max(score, 1.0)
    return min(score, 1.0)


def match_skills_from_sets(user_skills: List[str], job_skills: List[str]) -> dict:
    """Match user skills against job skills."""
    user_skill_set = {str(s).lower().strip() for s in user_skills} if user_skills else set()
    job_skill_set = {str(s).lower().strip() for s in job_skills} if job_skills else set()
    matched = user_skill_set & job_skill_set
    missing = job_skill_set - user_skill_set
    return {
        "matched": len(matched),
        "missing": len(missing),
        "score": len(matched) / len(job_skill_set) if job_skill_set else 0.0,
    }


def calculate_weighted_score(skill_result: dict, experience_result: float, role_result: float, location_result: float, education_result: float) -> tuple:
    """Calculate final weighted match score."""
    weights = {"skills": 0.4, "experience": 0.25, "role": 0.2, "location": 0.15}
    total = (
        skill_result["score"] * weights["skills"] +
        experience_result * weights["experience"] +
        role_result * weights["role"] +
        location_result * weights["location"]
    )
    return total, type('Breakdown', (), {
        'skills': type('S', (), {'score': skill_result["score"], 'matched': skill_result["matched"], 'missing': skill_result["missing"]})(),
        'experience': type('E', (), {'score': experience_result})(),
        'role': type('R', (), {'score': role_result})(),
        'location': type('L', (), {'score': location_result})(),
        'education': type('Ed', (), {'score': education_result})(),
        'total_applicable_weight': weights["skills"] + weights["experience"] + weights["role"] + weights["location"],
    })()


def generate_reasons(skill_result: dict, experience_result: float, role_result: float, location_result: float, education_result: float) -> List[str]:
    """Generate human-readable match reasons."""
    reasons = []
    if skill_result["score"] >= 0.6:
        reasons.append("Good skills match")
    else:
        reasons.append("Skills gap to address")
    if experience_result >= 0.7:
        reasons.append("Experience aligns well")
    if role_result >= 0.6:
        reasons.append("Role fits profile")
    if location_result >= 0.5:
        reasons.append("Location compatible")
    if education_result >= 0.5:
        reasons.append("Education requirements met")
    return reasons


class ScoringEngine:
    """Deterministic rule-based scoring engine for job matching."""
    
    def score_job(self, user_profile, resume_data, job) -> dict:
        """Score a job against user profile and resume."""
        # Skills matching
        user_skills = user_profile.skills or []
        skill_result = match_skills_from_sets(user_skills, job.required_skills or [])
        
        # Experience matching
        user_years = getattr(user_profile, 'years_experience', None)
        experience_result = compute_experience_score(
            user_years=user_years,
            resume_years=resume_data.get('years_of_experience') if resume_data else None,
            job_experience_level=job.experience_level,
        )
        
        # Role matching
        role_result = compute_role_score(
            preferred_roles=user_profile.preferred_roles or [],
            job_title=job.title,
            job_description=job.description,
        )
        
        # Location matching
        location_result = compute_location_score(
            preferred_locations=user_profile.preferred_locations or [],
            job_location=job.location,
            job_work_mode=job.work_mode,
        )
        
        # Education matching
        education_result = compute_education_score(
            resume_education=resume_data.get('education', []) if resume_data else [],
            user_education=getattr(user_profile, 'education', None),
            job_education_requirements=job.required_skills,
        )
        
        # Calculate final weighted score
        final_score, breakdown = calculate_weighted_score(
            skill_result=skill_result,
            experience_result=experience_result,
            role_result=role_result,
            location_result=location_result,
            education_result=education_result,
        )
        
        # Generate reasons
        reasons = generate_reasons(
            skill_result=skill_result,
            experience_result=experience_result,
            role_result=role_result,
            location_result=location_result,
            education_result=education_result,
        )
        
        return {
            "match_score": final_score,
            "match_category": "Good Match" if breakdown.total_applicable_weight > 0 and final_score / breakdown.total_applicable_weight * 100 >= 50 else "Fair Match",
            "reasons": reasons,
            "breakdown": {
                "skills": {
                    "score": breakdown.skills.score,
                    "matched": breakdown.skills.matched,
                    "missing": breakdown.skills.missing,
                },
                "experience": {
                    "score": breakdown.experience.score,
                },
                "role": {
                    "score": breakdown.role.score,
                    "matched": breakdown.role.matched,
                },
                "location": {
                    "score": breakdown.location.score,
                },
                "education": {
                    "score": breakdown.education.score,
                },
            }
        }