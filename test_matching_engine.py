"""Test script to verify matching engine imports and basic functionality."""
import sys
sys.path.insert(0, 'd:\\Projects\\Mini-Project')

from ai_engine.matching.skills import (
    normalize_skill,
    normalize_skills_list,
    match_skills_user_vs_job,
    expand_aliases_for_filtering,
)

from ai_engine.matching.scoring import (
    SkillMatchResult,
    ExperienceMatchResult,
    RoleMatchResult,
    LocationMatchResult,
    EducationMatchResult,
    MatchingBreakdown,
    MatchingResult,
    calculate_weighted_score,
    generate_reasons,
    match_skills_from_sets,
    compute_experience_score,
    compute_role_score,
    compute_location_score,
    compute_education_score,
    calculate_final_score,
)

print("=" * 60)
print("IMPORT TEST: All modules imported successfully")
print("=" * 60)

# Test skill normalization
print("\n1. Testing skill normalization...")
assert normalize_skill("JavaScript") == "javascript"
assert normalize_skill("PostgreSQL") == "postgresql"
assert normalize_skill("Node.js") == "nodejs"
assert normalize_skill("Python") == "python"
assert normalize_skill("Docker") == "docker"
print("   ✓ Skill normalization works")

# Test skill matching
print("\n2. Testing skill matching...")
user_skills = ["Python", "JavaScript", "Git"]
job_skills = ["Python", "React", "Docker"]
matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
assert "Python" in matched
assert percentage == 1/3
print(f"   ✓ Skills matched: {matched}, missing: {missing}, pct: {percentage}")

# Test no required skills
print("\n3. Testing no required skills...")
matched, missing, percentage = match_skills_user_vs_job(user_skills, [])
assert percentage == 0.0
print("   ✓ No required skills handled")

# Test experience scoring
print("\n4. Testing experience scoring...")
result = compute_experience_score(user_years=None, resume_years=None, job_experience_level="internship")
assert result.score == 20
print(f"   ✓ Internship no experience: score={result.score}")

result = compute_experience_score(user_years=5, resume_years=None, job_experience_level="senior")
assert result.score == 0
print(f"   ✓ Senior with 5 years: score={result.score}")

# Role matching
print("\n5. Testing role matching...")
result = compute_role_score(preferred_roles=["Software Engineer"], job_title="Software Engineer Position", job_description=None)
assert result.matched == True
assert result.score > 0
print(f"   ✓ Role match in title: score={result.score}, matched={result.matched}")

result2 = compute_role_score(preferred_roles=[], job_title="Software Engineer", job_description=None)
assert result2.score == 0
print(f"   ✓ No preferred roles: score={result2.score}")

# Location matching
print("\n6. Testing location matching...")
result = compute_location_score(preferred_locations=[], job_location=None, job_work_mode="remote")
assert result.score == 10
print(f"   ✓ Remote job no preference: score={result.score}")

result2 = compute_location_score(preferred_locations=["Boston"], job_location="Boston", job_work_mode="onsite")
assert result2.score == 10
print(f"   ✓ Exact location match: score={result2.score}")

# Education matching
print("\n7. Testing education matching...")
result = compute_education_score(resume_education=[], user_education=None, job_education_requirements=None)
assert result.score == 10
print(f"   ✓ No job requirements: score={result.score}")

result2 = compute_education_score(resume_education=[{"degree": "CS"}], user_education=None, job_education_requirements=None)
assert result2.score == 10
print(f"   ✓ No job requirements with resume edu: score={result2.score}")

# Weighted scoring
print("\n8. Testing weighted scoring...")
score, category = calculate_final_score(skill_score=45, experience_score=20, role_score=15, location_score=10, education_score=10)
assert score == 100.0
print(f"   ✓ Perfect score: {score}, category={category}")

score2, category2 = calculate_final_score(skill_score=30, experience_score=10, role_score=5, location_score=5, education_score=0)
assert score2 == 50.0  # (30+10+5+5+0)/(45+20+15+10+10) * 100 = 50/100*100 = 50
print(f"   ✓ Partial weights: score={score2}, category={category2}")

# Generate reasons
print("\n9. Testing reasons generation...")
reasons = generate_reasons(
    skill_result=SkillMatchResult(matched=["Python"], missing=["Docker"], match_percentage=2/3, score=30),
    experience_result=ExperienceMatchResult(score=18, available=True),
    role_result=RoleMatchResult(score=15, matched=True, available=True),
    location_result=LocationMatchResult(score=10, available=True),
    education_result=EducationMatchResult(score=10, available=True),
)
assert len(reasons) > 0
print(f"   ✓ Reasons generated: {len(reasons)} reasons")

# Test determinism
print("\n10. Testing determinism...")
from ai_engine.matching.skills import match_skills_user_vs_job
user_skills = ["Python", "JavaScript", "Git"]
job_skills = ["Python", "React", "Docker"]
results = []
for _ in range(5):
    matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
    results.append((matched, missing, percentage))
assert all(r == results[0] for r in results), "Not deterministic!"
print(f"   ✓ Deterministic: same inputs produce same outputs")

print("\n" + "=" * 60)
print("ALL TESTS PASSED")
print("=" * 60)
