"""Scoring module for SwipeHire job matching engine.

Implements the weighted scoring system defined in the M5 specification.
All scores are deterministic, explainable, and based on rule-based matching.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from ai_engine.matching.skills import (
    match_skills_user_vs_job,
    normalize_skills_list,
)


class MatchCategory:
    """Match category based on final score."""

    EXCELLENT = "Excellent Match"
    GOOD = "Good Match"
    FAIR = "Fair Match"
    POOR = "Poor Match"

    @classmethod
    def from_score(cls, score: float) -> str:
        """Get category label from numeric score (0-100)."""
        if score >= 80:
            return cls.EXCELLENT
        elif score >= 60:
            return cls.GOOD
        elif score >= 40:
            return cls.FAIR
        else:
            return cls.POOR


@dataclass
class SkillMatchResult:
    """Result of skills matching (45 points max)."""
    matched: List[str] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    match_percentage: float = 0.0
    score: int = 0  # out of 45 points
    available: bool = True

    @property
    def max_score(self) -> int:
        return 45 if self.available else 0


@dataclass
class ExperienceMatchResult:
    """Result of experience compatibility matching (20 points max)."""
    score: int = 0  # out of 20 points
    available: bool = True

    @property
    def max_score(self) -> int:
        return 20 if self.available else 0


@dataclass
class RoleMatchResult:
    """Result of preferred role compatibility matching (15 points max)."""
    score: int = 0  # out of 15 points
    matched: bool = False
    available: bool = True

    @property
    def max_score(self) -> int:
        return 15 if self.available else 0


@dataclass
class LocationMatchResult:
    """Result of location/work mode compatibility matching (10 points max)."""
    score: int = 0  # out of 10 points
    available: bool = True

    @property
    def max_score(self) -> int:
        return 10 if self.available else 0


@dataclass
class EducationMatchResult:
    """Result of education compatibility matching (10 points max)."""
    score: int = 0  # out of 10 points
    available: bool = True

    @property
    def max_score(self) -> int:
        return 10 if self.available else 0


@dataclass
class MatchingBreakdown:
    """Complete breakdown of all matching criteria."""
    skills: SkillMatchResult = field(default_factory=lambda: SkillMatchResult(available=True))
    experience: ExperienceMatchResult = field(default_factory=lambda: ExperienceMatchResult(available=True))
    role: RoleMatchResult = field(default_factory=lambda: RoleMatchResult(available=True))
    location: LocationMatchResult = field(default_factory=lambda: LocationMatchResult(available=True))
    education: EducationMatchResult = field(default_factory=lambda: EducationMatchResult(available=True))

    @property
    def total_applicable_weight(self) -> float:
        """Sum of weights for criteria that are available."""
        return sum(result.max_score for result in (
            self.skills, self.experience, self.role, self.location, self.education
        ))

    @property
    def max_possible_score(self) -> int:
        return self.total_applicable_weight


@dataclass
class MatchingResult:
    """Complete matching result for one job."""
    job_id: str
    match_score: float  # 0-100, rounded to 1 decimal
    match_category: str
    breakdown: MatchingBreakdown
    reasons: List[str] = field(default_factory=list)

    @property
    def numerator(self) -> int:
        """Sum of points earned from available criteria."""
        return sum(result.score for result in (
            self.breakdown.skills, self.breakdown.experience, self.breakdown.role,
            self.breakdown.location, self.breakdown.education
        ) if result.available)

    @property
    def applicable_weight_total(self) -> float:
        """Sum of weights for criteria that are applicable/available."""
        return self.breakdown.total_applicable_weight


def calculate_weighted_score(
    skill_result: SkillMatchResult,
    experience_result: ExperienceMatchResult,
    role_result: RoleMatchResult,
    location_result: LocationMatchResult,
    education_result: EducationMatchResult,
) -> Tuple[float, MatchingBreakdown]:
    """Calculate the final weighted match score.

    Formula: final_score = weighted_points / applicable_weight_total * 100

    Args:
        skill_result: Skills match result (45 points max)
        experience_result: Experience match result (20 points max)
        role_result: Role match result (15 points max)
        location_result: Location match result (10 points max)
        education_result: Education match result (10 points max)

    Returns:
        Tuple of (final_score_0_to_100, breakdown)
    """
    breakdown = MatchingBreakdown(
        skills=skill_result,
        experience=experience_result,
        role=role_result,
        location=location_result,
        education=education_result,
    )

    weighted_points = sum(
        result.score for result in (skill_result, experience_result, role_result,
                                    location_result, education_result)
        if result.available
    )

    applicable_weight_total = breakdown.total_applicable_weight

    if applicable_weight_total == 0:
        final_score = 0.0
    else:
        final_score = round(weighted_points / applicable_weight_total * 100, 1)

    # Cap at 100
    final_score = min(final_score, 100.0)

    # Determine category

    return final_score, breakdown


def generate_reasons(
    skill_result: SkillMatchResult,
    experience_result: ExperienceMatchResult,
    role_result: RoleMatchResult,
    location_result: LocationMatchResult,
    education_result: EducationMatchResult,
) -> List[str]:
    """Generate human-readable reasons for the match score."""
    reasons: List[str] = []

    # Skills reasons (45 points)
    if skill_result.available:
        if skill_result.matched:
            matched_str = ", ".join(skill_result.matched[:5])
            reasons.append(
                f"Your {matched_str} skills match the job requirements."
            )
        if skill_result.missing:
            missing_str = ", ".join(skill_result.missing[:3])
            reasons.append(
                f"Required skills missing from your profile and resume include {missing_str}."
            )
    # Experience reason (20 points)
    if experience_result.available:
        if experience_result.score == 20:
            reasons.append(
                "Your experience level matches the job requirements."
            )
        else:
            reasons.append(
                "Your experience is below the requested level."
            )

    # Role reason (15 points)
    if role_result.available:
        if role_result.matched:
            reasons.append(
                "Your preferred role matches the job title."
            )
        elif role_result.score > 0:
            reasons.append(
                "Your preferred role appears in the job description."
            )

        else:
            reasons.append("The role differs from your preferences.")

    # Location reason (10 points)
    if location_result.available:
        if location_result.score >= 8:
            reasons.append(
                "Location and work mode match your preferences."
            )
        elif location_result.score >= 5:
            reasons.append(
                "Location compatibility is partial based on available information."
            )

        else:
            reasons.append("The location or work mode differs from your preferences.")

    # Education reason (10 points)
    if education_result.available:
        if education_result.score == 10:
            reasons.append(
                "Your education matches the job requirements."
            )
        elif education_result.score > 0:
            reasons.append(
                "Education compatibility is partial based on available information."
            )

        else:
            reasons.append("Your recorded education differs from the job requirements.")

    return reasons


def match_skills_from_sets(
    user_skills: List[str],
    job_required_skills: List[str],
) -> SkillMatchResult:
    """Match user skills against job requirements using normalized comparison.

    Handles:
    - Case-insensitive matching
    - Skill alias normalization (JavaScript/JS, PostgreSQL/Postgres, etc.)
    - Partial vs. exact matches
    - Jobs with no required skills

    Returns SkillMatchResult with matched/missing skills and score out of 45.
    """
    matched, missing, percentage = match_skills_user_vs_job(user_skills, job_required_skills)
    return SkillMatchResult(
        matched=matched,
        missing=missing,
        match_percentage=percentage,
        score=round(percentage * 45),
        available=bool(normalize_skills_list(user_skills) and (matched or missing)),
    )


def compute_experience_score(
    user_years: Optional[float],
    resume_years: Optional[float],
    job_experience_level: Optional[str],
) -> ExperienceMatchResult:
    """Compare the reported experience band with the job's minimum band."""
    levels = {"internship": 0, "fresher": 0, "entry_level": 0.5, "junior": 1, "mid": 3, "senior": 5}
    minimum = levels.get((job_experience_level or "").strip().lower())
    years = user_years if user_years is not None else resume_years
    if minimum is None or years is None or years < 0:
        return ExperienceMatchResult(available=False)
    if years >= minimum or minimum == 0.5:
        return ExperienceMatchResult(score=20)
    return ExperienceMatchResult(score=round(20 * years / minimum))


def compute_role_score(
    preferred_roles: List[str],
    job_title: str,
    job_description: Optional[str],
) -> RoleMatchResult:
    """Compute preferred role compatibility (15 points max).

    Uses normalized text matching against job title and description.
    Avoids overly broad matching.
    """
    preferences = {role.strip().casefold() for role in preferred_roles if role.strip()}
    if not preferences:
        return RoleMatchResult(available=False)
    title = job_title.casefold()
    description = (job_description or "").casefold()
    if any(role in title for role in preferences):
        return RoleMatchResult(score=15, matched=True)
    if any(role in description for role in preferences):
        return RoleMatchResult(score=5)
    return RoleMatchResult()


def compute_location_score(
    preferred_locations: List[str],
    job_location: Optional[str],
    job_work_mode: Optional[str],
) -> LocationMatchResult:
    """Remote work is accessible from any preferred city."""
    preferences = {value.strip().casefold() for value in preferred_locations if value.strip()}
    location = (job_location or "").strip().casefold()
    if not preferences or (not location and not job_work_mode):
        return LocationMatchResult(available=False)
    if job_work_mode == "remote" or location == "remote" or location in preferences:
        return LocationMatchResult(score=10)
    if not location and preferences != {"remote"}:
        return LocationMatchResult(available=False)
    if location and any(value in location or location in value for value in preferences if value != "remote"):
        return LocationMatchResult(score=8)
    return LocationMatchResult()


def compute_education_score(
    resume_education: List[Dict],
    user_education: Optional[List[str]],
    job_education_requirements: Optional[List[str]],
) -> EducationMatchResult:
    """Compare explicit requirements with recorded education."""
    requirements = {value.strip().casefold() for value in job_education_requirements or [] if value.strip()}
    evidence = [*user_education] if user_education else []
    for entry in resume_education:
        evidence.extend(value for value in entry.values() if isinstance(value, str))
    text = " ".join(evidence).casefold().strip()
    if not requirements or not text:
        return EducationMatchResult(available=False)
    matched = sum(requirement in text for requirement in requirements)
    return EducationMatchResult(score=round(10 * matched / len(requirements)))


def calculate_final_score(
    skill_score: int,         # out of 45
    experience_score: int,    # out of 20
    role_score: int,          # out of 15
    location_score: int,      # out of 10
    education_score: int,     # out of 10
    weights: Optional[Dict[str, int]] = None,
) -> Tuple[float, str]:
    """Calculate final match score (0-100) and category.

    Uses the formula: weighted_points / applicable_weight_total * 100

    Args:
        skill_score: Points earned from skills (0-45)
        experience_score: Points earned from experience (0-20)
        role_score: Points earned from role (0-15)
        location_score: Points earned from location (0-10)
        education_score: Points earned from education (0-10)
        weights: Optional weight overrides (default: 45/20/15/10/10)

    Returns:
        Tuple of (final_score_0_to_100, category_label)
    """
    if weights is None:
        weights = {"skills": 45, "experience": 20, "role": 15, "location": 10, "education": 10}

    total_earned = skill_score + experience_score + role_score + location_score + education_score
    total_weight = sum(weights.values())

    if total_weight == 0:
        return 0.0, "Poor Match"

    final_score = round(total_earned / total_weight * 100, 1)
    final_score = min(final_score, 100.0)

    return final_score, MatchCategory.from_score(final_score)
