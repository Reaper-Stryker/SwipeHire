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
    expand_aliases_for_filtering,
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
        weights = {
            "skills": 45 if self.skills.available else 0,
            "experience": 20 if self.experience.available else 0,
            "role": 15 if self.role.available else 0,
            "location": 10 if self.location.available else 0,
            "education": 10 if self.education.available else 0,
        }
        return sum(weights.values())
    
    @property
    def max_possible_score(self) -> int:
        """Maximum possible score considering available criteria."""
        total = 0
        if self.skills.available:
            total += 45
        if self.experience.available:
            total += 20
        if self.role.available:
            total += 15
        if self.location.available:
            total += 10
        if self.education.available:
            total += 10
        return total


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
        return (
            self.breakdown.skills.score +
            self.breakdown.experience.score +
            self.breakdown.role.score +
            self.breakdown.location.score +
            self.breakdown.education.score
        )
    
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
    
    weighted_points = (
        skill_result.score +
        experience_result.score +
        role_result.score +
        location_result.score +
        education_result.score
    )
    
    applicable_weight_total = breakdown.total_applicable_weight
    
    if applicable_weight_total == 0:
        final_score = 0.0
    else:
        final_score = round(weighted_points / applicable_weight_total * 100, 1)
    
    # Cap at 100
    final_score = min(final_score, 100.0)
    
    # Determine category
    # category = MatchCategory.from_score(final_score)
    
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
                f"'{missing_str}' is listed as a required skill but was not found in your resume."
            )
        if not skill_result.matched and not skill_result.missing and skill_result.match_percentage == 0:
            # Job has required skills but user has none matching
            if skill_result.match_percentage == 0 and len(skill_result.missing) > 0:
                reasons.append(
                    "None of the required skills match your resume or profile."
                )
    
    # Experience reason (20 points)
    if experience_result.available:
        if experience_result.score > 0:
            reasons.append(
                "Your experience level matches the job requirements."
            )
        elif experience_result.score == 0 and experience_result.available:
            reasons.append(
                "Experience level does not match the job requirements."
            )
    
    # Role reason (15 points)
    if role_result.available:
        if role_result.matched:
            reasons.append(
                "Your preferred role matches the job title."
            )
        elif role_result.score > 0:
            reasons.append(
                "Your background is relevant to this job role."
            )
    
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
    
    # Education reason (10 points)
    if education_result.available:
        if education_result.score >= 8:
            reasons.append(
                "Your education matches the job requirements."
            )
        elif education_result.score >= 5:
            reasons.append(
                "Education compatibility is partial based on available information."
            )
    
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
    if not job_required_skills:
        # Job has no required skills - mark as available with 0 score
        # (weight will be redistributed by the caller)
        return SkillMatchResult(
            matched=[],
            missing=[],
            match_percentage=0.0,
            score=0,
            available=True,
        )
    
    # Normalize both sets
    user_normalized = normalize_skills_list(user_skills)
    job_normalized = normalize_skills_list(job_required_skills)
    
    # Find matched and missing
    matched = user_normalized & job_normalized
    missing = job_normalized - user_normalized
    
    # Calculate match percentage
    match_percentage = len(matched) / len(job_normalized) if job_normalized else 0.0
    
    # Score out of 45: proportional to match percentage
    score = int(round(match_percentage * 45))
    
    return SkillMatchResult(
        matched=sorted(list(matched)),
        missing=sorted(list(missing)),
        match_percentage=match_percentage,
        score=score,
        available=True,
    )


def compute_experience_score(
    user_years: Optional[float],
    resume_years: Optional[float],
    job_experience_level: Optional[str],
) -> ExperienceMatchResult:
    """Compute experience compatibility score (20 points max).
    
    Rules:
    - Job with no experience level: available, full 20 points
    - Internship/fresher roles with no user experience: full 20 points
    - User level at or below job level: proportional score
    - User level too low: 0 points
    - Missing info treated as unknown, not automatically penalized
    """
    # If job has no experience level requirement
    if not job_experience_level:
        return ExperienceMatchResult(score=20, available=True)
    
    job_level = job_experience_level.lower().strip()
    
    # If both user and resume have no experience info
    if user_years is None and resume_years is None:
        if job_level in {"internship", "entry_level", "fresher", "junior"}:
            return ExperienceMatchResult(score=20, available=True)
        return ExperienceMatchResult(score=10, available=True)
    
    # Extract effective years (take from either source, don't double-count)
    effective_years = None
    if user_years is not None:
        effective_years = user_years
    elif resume_years is not None:
        effective_years = resume_years
    
    # Map years to seniority level
    if effective_years is not None:
        if effective_years >= 5:
            user_level = "senior"
        elif effective_years >= 3:
            user_level = "mid"
        elif effective_years >= 1:
            user_level = "junior"
        elif effective_years >= 0.5:
            user_level = "entry_level"
        else:
            user_level = "fresher"
    else:
        user_level = "unknown"
    
    # Hierarchy ranking
    hierarchy = {
        "fresher": 1,
        "entry_level": 2,
        "junior": 3,
        "mid": 4,
        "senior": 5,
        "unknown": 0,
    }
    
    user_rank = hierarchy.get(user_level, 0)
    job_rank = hierarchy.get(job_level, 0)
    
    # If user level is at or above job level (students can apply for internships)
    if user_rank >= job_rank:
        if user_rank == job_rank:
            score = 20
        elif user_rank > job_rank:
            # User is overqualified - still full match
            score = 20
        else:
            # This shouldn't happen since user_rank >= job_rank
            score = 0
    else:
        # User level too low for this job
        # Calculate partial score based on how close
        if user_rank > 0 and job_rank > 0:
            score = int(round(20 * (user_rank / job_rank)))
        else:
            score = 0
    
    return ExperienceMatchResult(score=score, available=True)


def compute_role_score(
    preferred_roles: List[str],
    job_title: str,
    job_description: Optional[str],
) -> RoleMatchResult:
    """Compute preferred role compatibility (15 points max).
    
    Uses normalized text matching against job title and description.
    Avoids overly broad matching.
    """
    if not preferred_roles:
        # No preferred roles specified - available but neutral
        return RoleMatchResult(score=0, available=True, matched=False)
    
    normalized_title = job_title.lower().strip()
    normalized_preferred = [r.lower().strip() for r in preferred_roles if r]
    
    # Check for matches in job title
    title_matches = sum(
        1 for p in normalized_preferred if p in normalized_title
    )
    
    # Check for matches in job description
    desc_matches = 0
    if job_description:
        normalized_desc = job_description.lower().strip()
        desc_matches = sum(
            1 for p in normalized_preferred if p in normalized_desc
        )
    
    total_matches = title_matches + desc_matches
    
    if total_matches > 0:
        # At least one preferred role matches
        # Score: 5 points per title match, 3 per description match, capped at 15
        score = min(15, 5 * title_matches + 3 * desc_matches)
        matched = True
    else:
        # No preferred role matches - check if job title is general
        general_keywords = {
            "developer", "engineer", "analyst", "manager", 
            "coordinator", "specialist", "associate"
        }
        if any(kw in normalized_title for kw in general_keywords):
            # General role title - partial match
            score = 5
            matched = False
        else:
            # Specific role, no match
            score = 0
            matched = False
    
    return RoleMatchResult(score=score, matched=matched, available=True)


def compute_location_score(
    preferred_locations: List[str],
    job_location: Optional[str],
    job_work_mode: Optional[str],
) -> LocationMatchResult:
    """Compute location/work mode compatibility (10 points max).
    
    Rules:
    - No preferred locations: available, remote = 10, non-remote = 5
    - Job is remote: 10 points if remote is in preferences or no restrictions
    - Exact location match: 10 points
    - Partial match: 5 points
    - No match: 0 points (but available so weight redistributed)
    """
    normalized_preferred = [l.lower().strip() for l in preferred_locations if l]
    
    # If no preferred locations
    if not normalized_preferred:
        if job_work_mode and job_work_mode.lower() == "remote":
            return LocationMatchResult(score=10, available=True)
        return LocationMatchResult(score=5, available=True)
    
    # If job location is available
    if job_location:
        normalized_job = job_location.lower().strip()
        
        # Exact match
        if normalized_job in normalized_preferred:
            return LocationMatchResult(score=10, available=True)
        
        # Remote work mode
        job_is_remote = job_work_mode and job_work_mode.lower() == "remote"
        preferred_has_remote = any("remote" in p for p in normalized_preferred)
        
        if job_is_remote or preferred_has_remote:
            return LocationMatchResult(score=10, available=True)
        
        # Check if job location contains a preferred city substring (simplified)
        for pref in normalized_preferred:
            if pref in normalized_job or normalized_job in pref:
                return LocationMatchResult(score=8, available=True)
        
        # No meaningful match
        return LocationMatchResult(score=0, available=True)
    
    # Job location not available
    return LocationMatchResult(score=5, available=True)


def compute_education_score(
    resume_education: List[Dict],
    user_education: Optional[List[str]],
    job_education_requirements: Optional[List[str]],
) -> EducationMatchResult:
    """Compute education compatibility (10 points max).
    
    Rules:
    - No job education requirements: available, full 10 points
    - No resume or user education info: available, 0 points (not penalized)
    - Match found: 10 points
    - No match but requirements exist: 5 points (partial credit)
    """
    # If no job education requirements
    if not job_education_requirements:
        return EducationMatchResult(score=10, available=True)
    
    # If no resume education and no user education info
    if not resume_education and not user_education:
        return EducationMatchResult(score=0, available=True)
    
    # Build user education set
    user_edu_set = set()
    if user_education:
        user_edu_set = {str(e).lower().strip() for e in user_education}
    
    # Check resume education
    resume_edu_text = ""
    for edu in resume_education:
        degree = edu.get("degree", "") or ""
        institution = edu.get("institution", "") or ""
        resume_edu_text += degree.lower() + " "
        resume_edu_text += institution.lower() + " "
    
    # Check for matches
    matched = False
    
    if resume_education:
        for edu in resume_education:
            degree = edu.get("degree", "").lower() or ""
            institution = edu.get("institution", "").lower() or ""
            # Check if any user education appears in resume education
            if any(ue in degree or ue in institution for ue in user_edu_set):
                matched = True
                break
    
    # If no resume education but user education exists
    if not resume_education and user_education:
        # User education exists - check if any of it is relevant
        matched = len(user_edu_set) > 0
    
    if matched:
        return EducationMatchResult(score=10, available=True)
    else:
        # Requirements exist but no match found - partial credit
        return EducationMatchResult(score=5, available=True)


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
    
    # Determine category
    if final_score >= 80:
        category = "Excellent Match"
    elif final_score >= 60:
        category = "Good Match"
    elif final_score >= 40:
        category = "Fair Match"
    else:
        category = "Poor Match"
    
    return final_score, category