"""Unit tests for the SwipeHire job matching engine.

Tests the matching algorithm, scoring, and edge cases.
All tests are deterministic and based on rule-based matching.
"""

from __future__ import annotations

from ai_engine.matching.skills import (
    match_skills_user_vs_job,
    normalize_skill,
    normalize_skills_list,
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


class TestSkillNormalization:
    """Test skill normalization and alias handling."""

    def test_normalize_javascript(self):
        """JavaScript normalizes to 'javascript'."""
        assert normalize_skill("JavaScript") == "javascript"
        assert normalize_skill("javascript") == "javascript"
        assert normalize_skill("JS") == "javascript"

    def test_normalize_postgresql(self):
        """PostgreSQL normalizes to 'postgresql'."""
        assert normalize_skill("PostgreSQL") == "postgresql"
        assert normalize_skill("Postgres") == "postgresql"

    def test_normalize_nodejs(self):
        """Node.js/NodeJS normalizes to 'nodejs'."""
        assert normalize_skill("Node.js") == "nodejs"
        assert normalize_skill("NodeJS") == "nodejs"

    def test_normalize_python(self):
        """Python normalizes to 'python'."""
        assert normalize_skill("Python") == "python"

    def test_normalize_docker(self):
        """Docker normalizes to 'docker'."""
        assert normalize_skill("Docker") == "docker"

    def test_normalize_case_insensitive(self):
        """Normalization is case-insensitive."""
        assert normalize_skill("POSTGRESQL") == "postgresql"
        assert normalize_skill("postGRES") == "postgresql"


class TestSkillMatching:
    """Test skills matching between user and job."""

    def test_match_with_overlap(self):
        """When user has some required skills."""
        user_skills = ["Python", "JavaScript", "Git"]
        job_skills = ["Python", "React", "Docker"]
        
        matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
        
        assert "Python" in matched
        assert "Git" not in matched
        assert "React" not in matched
        assert "Docker" in missing
        assert "JavaScript" not in matched
        assert percentage == 1/3  # 1 of 3 skills match

    def test_no_overlap(self):
        """When user has none of the required skills."""
        user_skills = ["Excel", "PowerPoint"]
        job_skills = ["Python", "React"]
        
        matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
        
        assert matched == []
        assert len(missing) == 2
        assert percentage == 0.0

    def test_no_required_skills(self):
        """When job has no required skills."""
        user_skills = ["Python"]
        job_skills = []
        
        matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
        
        assert matched == []
        assert missing == []
        assert percentage == 0.0

    def test_case_insensitive(self):
        """Matching is case-insensitive via normalization."""
        user_skills = ["python"]
        job_skills = ["Python"]
        
        matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
        
        assert "Python" in matched  # Should match after normalization
        assert percentage == 1.0

    def test_alias_javascript_js(self):
        """JavaScript and JS should match via alias normalization."""
        user_skills = ["JS"]
        job_skills = ["JavaScript"]
        
        matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
        
        assert "JavaScript" in matched or "javascript" in matched
        assert percentage == 1.0


class TestSkillAliasExpansion:
    """Test skill alias expansion for database filtering."""

    def test_expand_javascript(self):
        """JS expands to include JavaScript and aliases."""
        expanded = expand_aliases_for_filtering(["JS"])
        assert "javascript" in expanded
        assert "js" in expanded

    def test_expand_postgresql(self):
        """Postgres expands to include PostgreSQL."""
        expanded = expand_aliases_for_filtering(["Postgres"])
        assert "postgresql" in expanded

    def test_no_alias_needed(self):
        """Skills without aliases just normalize."""
        expanded = expand_aliases_for_filtering(["Python"])
        assert "python" in expanded


class TestExperienceMatching:
    """Test experience compatibility scoring."""

    def test_no_job_requirement(self):
        """Missing job level excludes experience."""
        result = compute_experience_score(
            user_years=5,
            resume_years=None,
            job_experience_level=None,
        )
        assert result.score == 0
        assert not result.available

    def test_internship_no_experience(self):
        """Unknown experience excludes the criterion."""
        result = compute_experience_score(
            user_years=None,
            resume_years=None,
            job_experience_level="internship",
        )
        assert result.score == 0
        assert not result.available

    def test_junior_with_experience(self):
        """User with 2 years applying for junior role."""
        result = compute_experience_score(
            user_years=2,
            resume_years=None,
            job_experience_level="junior",
        )
        assert result.score > 0
        assert result.available

    def test_senior_with_no_experience(self):
        """User with no experience applying for senior role."""
        result = compute_experience_score(
            user_years=None,
            resume_years=None,
            job_experience_level="senior",
        )
        assert result.score == 0

    def test_fresher_with_no_requirement(self):
        """Missing job level excludes experience."""
        result = compute_experience_score(
            user_years=None,
            resume_years=None,
            job_experience_level=None,
        )
        assert result.score == 0
        assert not result.available


class TestRoleMatching:
    """Test preferred role compatibility."""

    def test_role_match_in_title(self):
        """Preferred role matches job title."""
        result = compute_role_score(
            preferred_roles=["Software Engineer"],
            job_title="Software Engineer Position",
            job_description=None,
        )
        assert result.matched == True
        assert result.score > 0

    def test_no_preferred_roles(self):
        """No preferred roles: available but neutral."""
        result = compute_role_score(
            preferred_roles=[],
            job_title="Software Engineer",
            job_description=None,
        )
        assert not result.available
        assert result.score == 0
        assert result.matched == False

    def test_general_job_title(self):
        """General job title with no specific preferred role match."""
        result = compute_role_score(
            preferred_roles=["Data Scientist"],
            job_title="Web Developer",
            job_description=None,
        )
        # A generic title does not establish a preferred role match.
        assert result.score == 0


class TestLocationMatching:
    """Test location/work mode compatibility."""

    def test_remote_job(self):
        """Remote job with no preferred locations has no location evidence."""
        result = compute_location_score(
            preferred_locations=[],
            job_location=None,
            job_work_mode="remote",
        )
        assert result.score == 0
        assert not result.available

    def test_remote_only_does_not_match_onsite(self):
        result = compute_location_score(["Remote"], "Boston", "onsite")
        assert result.available
        assert result.score == 0

    def test_exact_location_match(self):
        """Exact city match."""
        result = compute_location_score(
            preferred_locations=["Boston"],
            job_location="Boston",
            job_work_mode="onsite",
        )
        assert result.score == 10

    def test_remote_with_preference(self):
        """Remote job with remote in preferences."""
        result = compute_location_score(
            preferred_locations=["Remote", "Boston"],
            job_location="Boston",
            job_work_mode="remote",
        )
        assert result.score == 10


class TestEducationMatching:
    """Test education compatibility."""

    def test_no_job_requirements(self):
        """No education requirement excludes education."""
        result = compute_education_score(
            resume_education=[],
            user_education=None,
            job_education_requirements=None,
        )
        assert result.score == 0
        assert not result.available

    def test_match_found(self):
        """Education match found."""
        result = compute_education_score(
            resume_education=[{"degree": "Bachelor of Science in Computer Science"}],
            user_education=["Computer Science"],
            job_education_requirements=["Computer Science"],
        )
        assert result.score == 10
        assert result.available

    def test_no_match(self):
        """Unrelated education earns no points."""
        result = compute_education_score(
            resume_education=[{"degree": "Art History"}],
            user_education=None,
            job_education_requirements=["Computer Science"],
        )
        assert result.score == 0
        assert result.available

    def test_partial_education(self):
        result = compute_education_score([], ["Computer Science"], ["Computer Science", "Math"])
        assert result.score == 5
        assert result.available


class TestWeightedScoring:
    """Test weighted score calculation."""

    def test_full_weight_distribution(self):
        """Test calculate_final_score with all criteria available."""
        score, category = calculate_final_score(
            skill_score=45,
            experience_score=20,
            role_score=15,
            location_score=10,
            education_score=10,
        )
        assert score == 100.0
        assert category == "Excellent Match"

    def test_partial_weights(self):
        """Test with some criteria unavailable."""
        score, category = calculate_final_score(
            skill_score=30,    # 30/45
            experience_score=10,  # 10/20
            role_score=5,       # 5/15
            location_score=5,   # 5/10
            education_score=0,  # 0/10
        )
        # Total earned = 30+10+5+5+0 = 50
        # Total weight = 45+20+15+10+10 = 100
        # Score = 50/100 * 100 = 50.0
        assert score == 50.0

    def test_zero_earned(self):
        """All scores zero."""
        score, category = calculate_final_score(
            skill_score=0,
            experience_score=0,
            role_score=0,
            location_score=0,
            education_score=0,
        )
        assert score == 0.0

    def test_boundary_scores(self):
        """Test score boundaries."""
        for points, category in [(80, "Excellent Match"), (79, "Good Match"),
                                 (60, "Good Match"), (59, "Fair Match"),
                                 (40, "Fair Match"), (39, "Poor Match")]:
            score, label = calculate_final_score(points - 35, 20, 15, 0, 0)
            assert score == points
            assert label == category


class TestReasonsGeneration:
    """Test generation of human-readable match reasons."""

    def test_skills_reasons(self):
        """Skills generate appropriate reasons."""
        from ai_engine.matching.scoring import SkillMatchResult
        
        result = SkillMatchResult(
            matched=["Python", "FastAPI"],
            missing=["Docker"],
            match_percentage=2/3,
            score=30,
        )
        
        reasons = generate_reasons(
            skill_result=result,
            experience_result=ExperienceMatchResult(score=18, available=True),
            role_result=RoleMatchResult(score=15, matched=True, available=True),
            location_result=LocationMatchResult(score=10, available=True),
            education_result=EducationMatchResult(score=10, available=True),
        )
        
        assert len(reasons) > 0
        assert any("Python" in r for r in reasons)
        assert any("Docker" in r for r in reasons)


class TestDeterminism:
    """Test that matching is deterministic."""

    def test_same_input_same_output(self):
        """Same inputs always produce same outputs."""
        user_skills = ["Python", "JavaScript", "Git"]
        job_skills = ["Python", "React", "Docker"]
        
        # Run multiple times
        results = []
        for _ in range(5):
            matched, missing, percentage = match_skills_user_vs_job(user_skills, job_skills)
            results.append((matched, missing, percentage))
        
        # All results should be identical
        assert all(r == results[0] for r in results)


class TestEdgeCases:
    """Test edge cases in matching."""

    def test_empty_user_skills(self):
        """User with no skills applying for job with requirements."""
        matched, missing, percentage = match_skills_user_vs_job(
            user_skills=[],
            job_required_skills=["Python", "React"]
        )
        assert percentage == 0.0
        assert len(missing) == 2

    def test_empty_job_skills(self):
        """Job with no requirements."""
        matched, missing, percentage = match_skills_user_vs_job(
            user_skills=["Python"],
            job_required_skills=[]
        )
        assert percentage == 0.0
        assert matched == []

    def test_skill_aliases_normalization(self):
        """Aliases are properly normalized before matching."""
        # This tests the normalize_skill function directly
        assert normalize_skill("JS") == "javascript"
        assert normalize_skill("postgres") == "postgresql"
        assert normalize_skill("nodejs") == "nodejs"


# Run tests if called directly
if __name__ == "__main__":
    import sys
    
    # Run all test classes
    test_classes = [
        TestSkillNormalization,
        TestSkillMatching,
        TestSkillAliasExpansion,
        TestExperienceMatching,
        TestRoleMatching,
        TestLocationMatching,
        TestEducationMatching,
        TestWeightedScoring,
        TestReasonsGeneration,
        TestDeterminism,
        TestEdgeCases,
    ]
    
    passed = 0
    failed = 0
    
    for test_class in test_classes:
        instance = test_class()
        methods = [m for m in dir(instance) if m.startswith("test_")]
        
        for method_name in methods:
            try:
                getattr(instance, method_name)()
                passed += 1
            except Exception as e:
                print(f"FAILED: {test_class.__name__}.{method_name}: {e}")
                failed += 1
    
    print(f"\n{passed} passed, {failed} failed out of {passed + failed} tests")
    sys.exit(0 if failed == 0 else 1)