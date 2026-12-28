"""Verify matching engine imports work correctly."""
import sys
import os

# Add the project to path
sys.path.insert(0, r'd:\Projects\Mini-Project')

# Test imports
try:
    from ai_engine.matching.skills import normalize_skill, match_skills_from_sets
    from ai_engine.matching.scoring import (
        calculate_final_score,
        SkillMatchResult,
        ExperienceMatchResult,
    )
    print("✓ All matching engine modules import successfully")
    
    # Test basic functionality
    result = normalize_skill("JavaScript")
    assert result == "javascript", f"Expected 'javascript', got '{result}'"
    print(f"✓ normalize_skill('JavaScript') = '{result}'")
    
    # Test calculate_final_score
    score, category = calculate_final_score(
        skill_score=45, experience_score=20, role_score=15,
        location_score=10, education_score=10
    )
    assert score == 100.0, f"Expected 100.0, got {score}"
    assert category == "Excellent Match", f"Expected 'Excellent Match', got '{category}'"
    print(f"✓ calculate_final_score perfect scenario: {score}, {category}")
    
    score2, category2 = calculate_final_score(
        skill_score=30, experience_score=10, role_score=5,
        location_score=5, education_score=0
    )
    assert score2 == 50.0, f"Expected 50.0, got {score2}"
    print(f"✓ calculate_final_score partial: {score2}, {category2}")
    
    # Test match_skills_from_sets
    matched, missing = match_skills_from_sets(
        user_skills=["Python", "JavaScript"],
        job_required_skills=["Python", "React", "Docker"]
    )
    assert "Python" in matched
    assert "React" in missing
    print(f"✓ match_skills_from_sets: matched={matched}, missing={missing}")
    
    print("\n✅ All basic verification passed!")
    
except ImportError as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)
except AssertionError as e:
    print(f"✗ Assertion failed: {e}")
    sys.exit(1)
