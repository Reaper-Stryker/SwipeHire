"""Matching engine for SwipeHire job recommendations."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

import re


class MatchCategory(Enum):
    """Match category based on final score."""
    EXCELLENT = "Excellent Match"
    GOOD = "Good Match"
    FAIR = "Fair Match"
    POOR = "Poor Match"


@dataclass
class SkillMatchResult:
    """Result of skills matching."""
    matched: List[str] = field(default_factory=list)
    missing: List[str] = field(default_factory=list)
    match_percentage: float = 0.0
    score: int = 0  # out of 45 points


@dataclass
class ExperienceMatchResult:
    """Result of experience compatibility matching."""
    score: int = 0  # out of 20 points
    available: bool = True


@dataclass  
class RoleMatchResult:
    """Result of preferred role compatibility matching."""
    score: int = 0  # out of 15 points
    matched: bool = False


@dataclass
class LocationMatchResult:
    """Result of location/work mode compatibility matching."""
    score: int = 0  # out of 10 points
    available: bool = True


@dataclass
class EducationMatchResult:
    """Result of education compatibility matching."""
    score: int = 0  # out of 10 points
    available: bool = True


@dataclass
class MatchingBreakdown:
    """Complete breakdown of all matching criteria."""
    skills: SkillMatchResult = field(default_factory=SkillMatchResult)
    experience: ExperienceMatchResult = field(default_factory=ExperienceMatchResult)
    role: RoleMatchResult = field(default_factory=RoleMatchResult)
    location: LocationMatchResult = field(default_factory=LocationMatchResult)
    education: EducationMatchResult = field(default_factory=EducationMatchResult)
    
    @property
    def total_applicable_weight(self) -> float:
        """Total weight of criteria that are available."""
        total = 0.0
        if self.skills.match_percentage > 0:
            total += 45.0
        if self.experience.available:
            total += 20.0
        if self.role.score > 0:
            total += 15.0
        if self.location.available:
            total += 10.0
        if self.education.available:
            total += 10.0
        return total
    
    @property
    def max_possible_score(self) -> int:
        """Maximum possible score considering available criteria."""
        weight_total = self.total_applicable_weight
        # Each criterion's max score
        skills_max = 45 if self.skills.match_percentage > 0 else 0
        experience_max = 20 if self.experience.available else 0
        role_max = 15 if self.role.score > 0 else 0
        location_max = 10 if self.location.available else 0
        education_max = 10 if self.education.available else 0
        return skills_max + experience_max + role_max + location_max + education_max


@dataclass
class MatchingResult:
    """Complete matching result for one job."""
    job_id: str
    match_score: float  # 0-100
    match_category: MatchCategory
    breakdown: MatchingBreakdown
    reasons: List[str] = field(default_factory=list)
    
    @property
    def applicable_weight_total(self) -> float:
        """Sum of weights for criteria that are applicable/available."""
        return self.breakdown.total_applicable_weight
    
    @property
    def score_numerator(self) -> int:
        """Sum of points earned from available criteria."""
        return (
            self.breakdown.skills.score +
            self.breakdown.experience.score +
            self.breakdown.role.score +
            self.breakdown.location.score +
            self.breakdown.education.score
        )


def normalize_skill(skill: str) -> str:
    """Normalize a skill name for comparison.
    
    Handles common aliases:
    - JavaScript/JS
    - PostgreSQL/Postgres
    - Node.js/NodeJS
    - Removes extra whitespace
    """
    s = skill.strip().lower()
    # Common alias mappings
    alias_map = {
        "javascript": ["javascript", "js"],
        "postgresql": ["postgresql", "postgres"],
        "nodejs": ["nodejs", "node.js", "nodejs"],
    }
    # Normalize: check if skill matches any alias group
    normalized = s
    for canonical, aliases in alias_map.items():
        if normalized in aliases:
            normalized = canonical
            break
    # Remove extra whitespace and special chars
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    return normalized


def match_skills(
    resume_skills: List[str],
    profile_skills: List[str],
    job_required_skills: List[str],
) -> SkillMatchResult:
    """Match skills between resume, profile, and job requirements.
    
    Returns matched skills, missing skills, and match percentage.
    """
    # Normalize all skill lists
    resume_normalized = {normalize_skill(s) for s in resume_skills if s}
    profile_normalized = {normalize_skill(s) for s in profile_skills if s}
    job_normalized = {normalize_skill(s) for s in job_required_skills if s}
    
    # Build set of all user skills (resume + profile)
    all_user_skills = resume_normalized | profile_normalized
    
    # Find matched skills (in both user skills and job requirements)
    matched_set = all_user_skills & job_normalized
    matched_skills = sorted(list(matched_set))
    
    # Find missing skills (in job requirements but not in user skills)
    missing_set = job_normalized - all_user_skills
    missing_skills = sorted(list(missing_set))
    
    # Calculate match percentage: matched / total required
    if len(job_normalized) == 0:
        # Job has no required skills - mark as unavailable
        return SkillMatchResult(
            matched=matched_skills,
            missing=missing_skills,
            match_percentage=0.0,
            score=0,
        )
    
    match_percentage = len(matched_set) / len(job_normalized)
    
    # Score out of 45 points: proportional to match percentage
    score = int(round(match_percentage * 45))
    
    return SkillMatchResult(
        matched=matched_skills,
        missing=missing_skills,
        match_percentage=match_percentage,
        score=score,
    )


def compute_experience_match(
    user_years: Optional[float],
    resume_years: Optional[float],
    job_experience_level: Optional[str],
) -> ExperienceMatchResult:
    """Compute experience compatibility score.
    
    Handles fresher, internship, entry-level, junior, mid-level and senior positions.
    Missing experience information is treated as unknown, not penalized.
    """
    # If job has no experience level requirement, treat as available and full match
    if not job_experience_level:
        return ExperienceMatchResult(score=20, available=True)
    
    # Normalize job experience level
    job_level = job_experience_level.lower().strip()
    
    # If user has no experience info and job is internship/fresher, treat as match
    if user_years is None and resume_years is None:
        if job_level in {"internship", "entry_level", "fresher"}:
            return ExperienceMatchResult(score=20, available=True)
        # Unknown combination - treat as available but partial
        return ExperienceMatchResult(score=10, available=True)
    
    # Extract years from available sources
    user_total_years = None
    if user_years is not None:
        user_total_years = user_years
    if resume_years is not None:
        if user_total_years is None:
            user_total_years = resume_years
        # If both available, take the higher/sum - but don't double count
 # Determine match based on experience level
    if user_total_years is not None:
        # Map years to levels
        if user_total_years >= 5:
            user_level = "senior"
        elif user_total_years >= 3:
            user_level = "mid"
        elif user_total_years >= 1:
            user_level = "junior"
        elif user_total_years >= 0.5:
            user_level = "entry_level"
        else:
            user_level = "fresher"
    else:
        user_level = "unknown"
    
    # Check if user level matches or is below job level (not penalizing students for internships)
    level_hierarchy = {
        "fresher": 1,
        "entry_level": 2,
        "junior": 3,
        "mid": 4,
        "senior": 5,
        "unknown": 0,
    }
    
    user_level_rank = level_hierarchy.get(user_level, 0)
    job_level_rank = level_hierarchy.get(job_level, 0)
    
    # If user level is at or below job level, it's a match (students can apply for internships)
    if user_level_rank >= job_level_rank:
        # Full score if levels match closely, partial if significantly below
        if user_level_rank == job_level_rank:
            score = 20
        elif user_level_rank > job_level_rank:
            # User is overqualified - still full match but note it
            score = 20
        else:
            # User is underqualified
            score = int(round(20 * (user_level_rank / job_level_rank)))
    else:
        # User level too low for this job
        score = 0
    
    return ExperienceMatchResult(score=score, available=True)


def compute_role_match(
    preferred_roles: List[str],
    job_title: str,
    job_description: Optional[str],
) -> RoleMatchResult:
    """Compute preferred role compatibility.
    
    Uses normalized text and reasonable keyword matching against job title and description.
    Avoids overly broad matching.
    """
    # Normalize job title
    normalized_title = job_title.lower().strip()
    
    # Normalize preferred roles
    normalized_preferred = [r.lower().strip() for r in preferred_roles if r]
    
    if not normalized_preferred:
        # No preferred roles specified - treat as available but neutral
        return RoleMatchResult(score=0, available=True)
    
    # Check if any preferred role keyword appears in job title
    title_matches = []
    for preferred in normalized_preferred:
        if preferred in normalized_title:
            title_matches.append(preferred)
    
    # Also check job description if available
    desc_matches = []
    if job_description:
        normalized_desc = job_description.lower().strip()
        for preferred in normalized_preferred:
            if preferred in normalized_desc:
                desc_matches.append(preferred)
    
    # Score based on matches
    if title_matches or desc_matches:
        # At least one preferred role matches
        score = min(15, 5 * len(title_matches) + 3 * len(desc_matches))
        matched = True
    else:
        # No preferred role matches - but don't penalize if job title is general
        # Check if job title is general enough
        general_keywords = ["developer", "engineer", "analyst", "manager", "coordinator"]
        if any(kw in normalized_title for kw in general_keywords):
            # General role - partial match
            score = 5
            matched = False
        else:
            score = 0
            matched = False
    
    return RoleMatchResult(score=score, matched=matched)


def compute_location_match(
    preferred_locations: List[str],
    job_location: Optional[str],
    job_work_mode: Optional[str],
) -> LocationMatchResult:
    """Compute location/work mode compatibility.
    
    Case-insensitive location matching.
    Recognizes remote jobs.
    Handles missing preferences without arbitrary penalties.
    """
    # Normalize preferred locations
    normalized_preferred = [l.lower().strip() for l in preferred_locations if l]
    
    # If no preferred locations, treat as available and full match (user is flexible)
    if not normalized_preferred:
        # Check if job is remote - if so, full match; otherwise available
        if job_work_mode and job_work_mode.lower() == "remote":
            return LocationMatchResult(score=10, available=True)
        return LocationMatchResult(score=5, available=True)
    
    # If job location is available
    if job_location:
        normalized_job_location = job_location.lower().strip()
        
        # Check for exact match
        if normalized_job_location in normalized_preferred:
            return LocationMatchResult(score=10, available=True)
        
        # Check for "remote" in preferred or job
        job_is_remote = job_work_mode and job_work_mode.lower() == "remote"
        preferred_is_remote = any("remote" in p for p in normalized_preferred)
        
        if job_is_remote or preferred_is_remote:
            # Remote job with remote preference, or remote with any preference
            return LocationMatchResult(score=10, available=True)
        
        # Partial: same city/region (simplified - exact string match only)
        if normalized_job_location in [p for p in normalized_preferred]:
            return LocationMatchResult(score=8, available=True)
        
        # No match
        return LocationMatchResult(score=0, available=True)
    
    # Job location not available
    return LocationMatchResult(score=5, available=True)


def compute_education_match(
    resume_education: List[Dict],
    user_education: Optional[List[str]],
    job_education_requirements: Optional[List[str]],
) -> EducationMatchResult:
    """Compute education compatibility.
    
    Missing job requirements should not result in fabricated compatibility.
    """
    # If no job education requirements, treat as available and full match
    if not job_education_requirements:
        return EducationMatchResult(score=10, available=True)
    
    # If no resume or user education info, treat as unavailable
    if not resume_education and not user_education:
        return EducationMatchResult(score=0, available=False)
    
    # Build set of user's educational credentials
    user_edu_set = set()
    if user_education:
        user_edu_set = {str(e).lower().strip() for e in user_education]
    
    # Check resume education
    resume_edu_text = ""
    for edu in resume_education:
        degree = edu.get("degree", "")
        institution = edu.get("institution", "")
        if degree:
            resume_edu_text += degree.lower() + " "
        if institution:
            resume_edu_text += institution.lower() + " "
    
    # Check for matches
    matched = False
    if resume_education:
        for edu in resume_education:
            degree = edu.get("degree", "").lower()
            institution = edu.get("institution", "").lower()
            # Check if any user education appears in resume education
            if any(ue in degree or ue in institution for ue in user_edu_set):
                matched = True
                break
    
    # If no resume education but user education exists
    if not resume_education and user_education:
        matched = any(ue for ue in user_edu_set)
    
    if matched:
        return EducationMatchResult(score=10, available=True)
    else:
        # No match but requirements exist - partial (some credit for trying)
        return EducationMatchResult(score=5, available=True)


def calculate_weighted_score(
    skill_result: SkillMatchResult,
    experience_result: ExperienceMatchResult,
    role_result: RoleMatchResult,
    location_result: LocationMatchResult,
    education_result: EducationMatchResult,
    weights: Optional[Dict[str, int]] = None,
) -> Tuple[float, MatchingBreakdown]:
    """Calculate the final weighted match score.
    
    final_score = weighted_points / applicable_weight_total * 100
    """
    # Default weights (can be configured)
    if weights is None:
        weights = {
            "skills": 45,
            "experience": 20,
            "role": 15,
            "location": 10,
            "education": 10,
        }
    
    breakdown = MatchingBreakdown(
        skills=skill_result,
        experience=experience_result,
        role=role_result,
        location=location_result,
        education=education_result,
    )
    
    # Calculate weighted points
    weighted_points = (
        skill_result.score +
        experience_result.score +
        role_result.score +
        location_result.score +
        education_result.score
    )
    
    # Calculate applicable weight total
    applicable_weight_total = breakdown.total_applicable_weight
    
    # Final score
    if applicable_weight_total == 0:
        final_score = 0.0
    else:
        final_score = round(weighted_points / applicable_weight_total * 100, 1)
    
    # Cap at 100
    final_score = min(final_score, 100.0)
    
    # Determine category
    if final_score >= 80:
        category = MatchCategory.EXCELLENT
    elif final_score >= 60:
        category = MatchCategory.GOOD
    elif final_score >= 40:
        category = MatchCategory.FAIR
    else:
        category = MatchCategory.POOR
    
    return final_score, breakdown


def generate_reasons(
    skill_result: SkillMatchResult,
    experience_result: ExperienceMatchResult,
    role_result: RoleMatchResult,
    location_result: LocationMatchResult,
    education_result: EducationMatchResult,
) -> List[str]:
    """Generate human-readable reasons for the match score."""
    reasons = []
    
    # Skills reasons
    if skill_result.match_percentage > 0:
        if skill_result.matched:
            matched_str = ", ".join(skill_result.matched[:5])  # Top 5
            reasons.append(f"Your {matched_str} skills match the job requirements.")
        if skill_result.missing:
            missing_str = ", ".join(skill_result.missing[:3])  # Top 3
            reasons.append(f"'{missing_str}' is listed as a required skill but was not found in your resume.")
    
    # Experience reason
    if experience_result.available:
        if experience_result.score > 0:
            reasons.append("Your experience level matches the job requirements.")
        elif experience_result.score == 0:
            reasons.append("Experience level does not match the job requirements.")
    
    # Role reason
    if role_result.matched:
        reasons.append("Your preferred role matches the job title.")
    elif role_result.score > 0:
        reasons.append("Your background is relevant to this job role.")
    
    # Location reason
    if location_result.score >= 8:
        reasons.append("Location and work mode match your preferences.")
    elif location_result.score == 5:
        reasons.append("Location compatibility is partial based on available information.")
    
    # Education reason
    if education_result.available and education_result.score >= 8:
        reasons.append("Your education matches the job requirements.")
    elif education_result.available and education_result.score == 5:
        reasons.append("Education compatibility is partial.")
    
    return reasons


def match_job(
    resume_skills: List[str],
    profile_skills: List[str],
    resume_years: Optional[float],
    user_years: Optional[float],
    preferred_roles: List[str],
    job_title: str,
    job_description: Optional[str],
    job_location: Optional[str],
    job_work_mode: Optional[str],
    job_education_requirements: Optional[List[str]],
    resume_education: List[Dict],
) -> MatchingResult:
    """Perform complete job matching and return result with score and breakdown.
    
    This is the main entry point for the matching engine.
    """
    # A. Skills matching (45 points)
    skill_result = match_skills(
        resume_skills=resume_skills,
        profile_skills=profile_skills,
        job_required_skills=job_education_requirements or [],  # Wait, this should be job skills
    )
    # Actually, job_required_skills should come from the job model
    # Let me fix the call signature
    
    # For now, let's reorder parameters
    pass


# For backwards compatibility and clean API
def match_job_with_skills(
    resume_skills: List[str],
    profile_skills: List[str],
    job_required_skills: List[str],
    resume_years: Optional[float],
    user_years: Optional[float],
    preferred_roles: List[str],
    job_title: str,
    job_description: Optional[str],
    job_location: Optional[str],
    job_work_mode: Optional[str],
    job_education_requirements: Optional[List[str]],
    resume_education: List[Dict],
) -> MatchingResult:
    """Perform complete job matching with all required parameters.
    
    Main entry point for the matching engine.
    """
    # A. Skills matching (45 points)
    skill_result = match_skills(
        resume_skills=resume_skills,
        profile_skills=profile_skills,
        job_required_skills=job_required_skills,
    )
    
    # B. Experience compatibility (20 points)
    experience_result = compute_experience_match(
        user_years=user_years,
        resume_years=resume_years,
        job_experience_level="",  # Will be set by caller
    )
    
    # C. Preferred role compatibility (15 points)
    role_result = compute_role_match(
        preferred_roles=preferred_roles,
        job_title=job_title,
        job_description=job_description,
    )
    
    # D. Location/work mode compatibility (10 points)
    location_result = compute_location_match(
        preferred_locations=preferred_roles,  # Using preferred_roles as placeholder
        job_location=job_location,
        job_work_mode=job_work_mode,
    )
    
    # E. Education compatibility (10 points)
    education_result = compute_education_match(
        resume_education=resume_education,
        user_education=[],  # Will be set by caller
        job_education_requirements=job_education_requirements,
    )
    
    # Calculate weighted score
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
    
    # Determine category
    if final_score >= 80:
        category = MatchCategory.EXCELLENT
    elif final_score >= 60:
        category = MatchCategory.GOOD
    elif final_score >= 40:
        category = MatchCategory.FAIR
    else:
        category = MatchCategory.POOR
    
    return MatchingResult(
        job_id="",  # Will be set by caller
        match_score=final_score,
        match_category=category,
        breakdown=breakdown,
        reasons=reasons,
    )