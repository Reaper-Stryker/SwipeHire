"""Skill alias normalization and matching for SwipeHire job matching engine.

Handles common skill variations such as:
- JavaScript ↔ JS
- PostgreSQL ↔ Postgres
- Node.js ↔ NodeJS
- Ensures case-insensitive matching
- Prevents incorrect partial matches
"""

import re
from typing import Set, List, Optional


# Common skill alias mappings (canonical form -> list of aliases)
SKILL_ALIASES: dict[str, list[str]] = {
    "javascript": ["javascript", "js", "node", "node.js"],
    "postgresql": ["postgresql", "postgres", "psql"],
    "nodejs": ["nodejs", "node.js", "node js"],
    "typescript": ["typescript", "ts"],
    "react": ["react", "reactjs"],
    "python": ["python", "py"],
    "docker": ["docker", "dockerize"],
    "git": ["git", "github"],
    "aws": ["aws", "amazon web services"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
}


def normalize_skill(skill: str) -> str:
    """Normalize a skill name to its canonical form.
    
    Args:
        skill: Raw skill string from resume, profile, or job description
        
    Returns:
        Canonical normalized skill name (lowercase, trimmed, alias-resolved)
    """
    if not skill:
        return ""
    
    s = skill.strip().lower()
    
    # Check against known aliases
    for canonical, aliases in SKILL_ALIASES.items():
        if s in aliases:
            return canonical
    
    # Return as-is if no alias match (already lowercase, trimmed)
    return re.sub(r'\s+', ' ', s).strip()


def normalize_skills_list(skills: List[str]) -> Set[str]:
    """Normalize a list of skills into a set of canonical forms.
    
    Args:
        skills: List of raw skill strings
        
    Returns:
        Set of normalized canonical skill names
    """
    return {normalize_skill(s) for s in skills if s}


def match_skills_user_vs_job(
    user_skills: List[str],
    job_required_skills: List[str],
) -> Tuple[List[str], List[str], float]:
    """Match user skills against job requirements.
    
    Args:
        user_skills: Combined skills from resume and profile
        job_required_skills: Required skills from job posting
        
    Returns:
        Tuple of (matched_skills, missing_skills, match_percentage)
    """
    if not job_required_skills:
        return [], [], 0.0
    
    user_normalized = normalize_skills_list(user_skills)
    job_normalized = normalize_skills_list(job_required_skills)
    
    # Find matched skills (in both user and job requirements)
    matched = user_normalized & job_normalized
    matched_list = sorted(list(matched))
    
    # Find missing skills (in job requirements but not in user skills)
    missing = job_normalized - user_normalized
    missing_list = sorted(list(missing))
    
    # Match percentage: matched / total required
    match_percentage = len(matched) / len(job_normalized)
    
    return matched_list, missing_list, match_percentage


def expand_aliases_for_filtering(skills: List[str]) -> List[str]:
    """Expand skills with their aliases for better database filtering.
    
    When filtering jobs by skill in the database, expand each skill to its
    aliases so that a user with 'JS' can match jobs requiring 'JavaScript'.
    
    Args:
        skills: List of raw skill strings
        
    Returns:
        Expanded list including aliases
    """
    expanded = set()
    for skill in skills:
        normalized = normalize_skill(skill)
        expanded.add(normalized)
        # Add aliases
        for canonical, aliases in SKILL_ALIASES.items():
            if normalized == canonical:
                expanded.update(aliases)
            elif normalized in aliases:
                expanded.add(canonical)
    return sorted(list(expanded))


# Export commonly used functions
__all__ = [
    "normalize_skill",
    "normalize_skills_list",
    "match_skills_user_vs_job",
    "expand_aliases_for_filtering",
]