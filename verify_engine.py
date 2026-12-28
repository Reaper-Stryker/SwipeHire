"""Review matching engine - verify key algorithms."""
import sys
sys.path.insert(0, r'd:\Projects\Mini-Project')

from ai_engine.matching.skills import (
    normalize_skill, normalize_skills_list, match_skills_from_sets,
    expand_aliases_for_filtering
)
from ai_engine.matching.scoring import (
    calculate_final_score, SkillMatchResult, ExperienceMatchResult,
    RoleMatchResult, LocationMatchResult, EducationMatchResult,
    MatchingBreakdown, MatchingResult, generate_reasons,
    compute_experience_score, compute_role_score, compute_location_score,
    compute_education_score, match_skills_from_sets
)

print("=" * 60)
print("MATCHING ENGINE VERIFICATION")
print("=" * 60)

# 1. Skill normalization and aliases
print("\n1. SKILL NORMALIZATION")
print("-" * 40)
tests = [
    ("JavaScript", "javascript"),
    ("JS", "javascript"),
    ("PostgreSQL", "postgresql"),
    ("Postgres", "postgresql"),
    ("Node.js", "nodejs"),
    ("NodeJS", "nodejs"),
    ("Python", "python"),
    ("Docker", "docker"),
]
all_pass = True
for input_val, expected in tests:
    result = normalize_skill(input_val)
    status = "✓" if result == expected else "✗"
    if result != expected:
        all_pass = False
    print(f"  {status} normalize_skill('{input_val}') = '{result}' (expected '{expected}')")
print(f"  Overall: {'PASS' if all_pass else 'FAIL'}")

# 2. Skill matching
print("\n2. SKILL MATCHING")
print("-" * 40)
user_skills = ["Python", "JavaScript", "Git"]
job_skills = ["Python", "React", "Docker"]

matched, missing, percentage = match_skills_from_sets(user_skills, job_skills)
print(f"  User: {user_skills}")
print(f"  Job:  {job_skills}")
print(f"  Matched: {matched}")
print(f"  Missing: {missing}")
print(f"  Percentage: {percentage} (expected {1/3})")
pct_expected = 1/3
pct_actual = percentage
status = "✓" if abs(pct_actual - pct_expected) < 0.01 else "✗"
if abs(pct_actual - pct_expected) >= 0.01:
    all_pass = False
print(f"  {'PASS' if status == '✓' else 'FAIL'} (got {pct_actual}, expected {pct_expected})")

# 3. Experience scoring
print("\n3. EXPERIENCE SCORING")
print("-" * 40)
tests_exp = [
    ("no requirement", None, None, "internship", 20),
    ("internship no exp", None, None, "internship", 20),
    ("senior 5yrs", 5, None, "senior", 0),
    ("junior 2yrs", 2, None, "junior", 20),  # 2yrs >= 1yr junior
]
for desc, uyr, ryr, jlevel, expected in tests_exp:
    result = compute_experience_score(uyr, ryr, jlevel)
    status = "✓" if result.score == expected else "✗"
    if result.score != expected:
        all_pass = False
    print(f"  {status} {desc}: score={result.score} (expected {expected}, available={result.available})")

# 4. Role scoring
print("\n4. ROLE SCORING")
print("-" * 40)
tests_role = [
    ("match in title", ["Software Engineer"], "Software Engineer Position", None, True, 15),
    ("no preferred", [], "Software Engineer", None, False, 0),
    ("general title", ["Data Scientist"], "Web Developer", None, False, 5),
]
for desc, prefs, title, descr, matched_exp, expected in tests_role:
    result = compute_role_score(prefs, title, descr)
    matched_status = "✓" if result.matched == matched_exp else "✗"
    score_status = "✓" if result.score == expected else "✗"
    if result.matched != matched_exp or result.score != expected:
        all_pass = False
    print(f"  {matched_status}/✗ {desc}: matched={result.matched}, score={result.score} (expected {expected})")

# 5. Location scoring
print("\n5. LOCATION SCORING")
print("-" * 40)
tests_loc = [
    ("remote no pref", [], None, "remote", 10),
    ("exact match", ["Boston"], "Boston", "onsite", 10),
    ("remote with pref", ["Remote", "Boston"], "Boston", "remote", 10),
]
for desc, prefs, loc, wm, expected in tests_loc:
    result = compute_location_score(prefs, loc, wm)
    status = "✓" if result.score == expected else "✗"
    if result.score != expected:
        all_pass = False
    print(f"  {status} {desc}: score={result.score} (expected {expected}, available={result.available})")

# 6. Education scoring
print("\n6. EDUCATION SCORING")
print("-" * 40)
tests_edu = [
    ("no requirements", [], None, None, 10),
    ("match found", [{"degree": "CS"}], ["Computer Science"], None, 10),
    ("no match partial", [{"degree": "Art History"}], None, ["Computer Science"], 5),
]
for desc, resume_edu, user_edu, job_edu, expected in tests_edu:
    result = compute_education_score(resume_edu, user_edu, job_edu)
    status = "✓" if result.score == expected else "✗"
    if result.score != expected:
        all_pass = False
    print(f"  {status} {desc}: score={result.score} (expected {expected}, available={result.available})")

# 7. Weighted score calculation
print("\n7. WEIGHTED SCORE CALCULATION")
print("-" * 40)
# Perfect score
s, cat = calculate_final_score(45, 20, 15, 10, 10)
print(f"  Perfect: score={s}, category={cat} (expected 100.0, Excellent Match)")
if s != 100.0 or cat != "Excellent Match": all_pass = False

# Partial weights - need to verify math
# skill=30/45, exp=10/20, role=5/15, loc=5/10, edu=0/10
# earned = 30+10+5+5+0 = 50
# total_weight = 45+20+15+10+10 = 100
# score = 50/100*100 = 50.0
s2, cat2 = calculate_final_score(30, 10, 5, 5, 0)
print(f"  Partial: score={s2}, category={cat2} (expected 50.0)")
if s2 != 50.0: all_pass = False

# Zero earned
s3, cat3 = calculate_final_score(0, 0, 0, 0, 0)
print(f"  Zero: score={s3}, category={cat3} (expected 0.0)")
if s3 != 0.0: all_pass = False

# 8. Missing information handling
print("\n8. MISSING INFORMATION HANDLING")
print("-" * 40)
# Key distinction: unavailable vs. applicable but zero
# Unavailable: weight excluded from denominator
# Applicable but zero: weight retained, score = 0

# Test: no job education requirements -> full 10 points available
edu_result = compute_education_score([], None, None)
print(f"  No job education requirements: score={edu_result.score}, available={edu_result.available}")
assert edu_result.score == 10 and edu_result.available == True

# Test: no resume edu, no user edu, no job requirements -> available but 0
edu_result2 = compute_education_score([], None, None)
print(f"  No resume/user edu, no job reqs: score={edu_result2.score}, available={edu_result2.available}")
# This should be available=True, score=10 (no requirements means full points)

# Test: experience with no job requirement
exp_result = compute_experience_score(None, None, None)
print(f"  No job experience requirement: score={exp_result.score}, available={exp_result.available}")
assert exp_result.score == 20 and exp_result.available == True

print("\n" + "=" * 60)
print(f"OVERALL: {'PASS' if all_pass else 'FAIL - see issues above'}")
print("=" * 60)
