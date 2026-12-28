from fastapi import APIRouter, Depends, status
from app.core.deps import get_current_user
from app.core.responses import success_response
from app.models.user import User
from ai_engine.matching.scoring import (
  calculate_weighted_score,
  generate_reasons,
  match_skills_from_sets,
  compute_experience_score,
  compute_role_score,
  compute_location_score,
  compute_education_score,
)


router = APIRouter()


@router.get("/recommended", summary="Get AI-matched jobs for current user")
def get_recommended_jobs(
  current_user: User = Depends(get_current_user),
  db: Session = Depends(get_db),
):
  """Get AI-matched jobs personalized for the current user based on their resume and profile."""
  from app.services.user import get_user_profile
  from app.services.resume import get_parsed_resume
  from app.repositories.job_repository import list_jobs, get_filter_options
  
  try:
    # Get user's profile and resume data
    from app.services.user import get_user_profile
    profile = get_user_profile(db, current_user.id)
    
    # Get user's resume parsed data
    from app.services.resume import get_parsed_resume
    resume_data = get_parsed_resume(db, current_user.id)
    
    # Get active jobs
    from app.repositories.job_repository import list_jobs, get_filter_options
    jobs, total, total_pages = list_jobs(
      db,
      active_only=True,
      page=1,
      limit=12,
      user_id=current_user.id,
    )
    
    # Get filter options for scoring
    filter_options = get_filter_options(db)
    
    # Match each job against the user profile
    matched_jobs = []
    for job in jobs:
      # Skills matching
      user_skills = profile.get('skills', []) or []
      skill_result = match_skills_from_sets(user_skills, job.required_skills or [])
      
      # Experience matching
      user_years = profile.get('years_experience')  # from profile
      experience_result = compute_experience_score(
        user_years=user_years,
        resume_years=resume_data.get('years_of_experience'),
        job_experience_level=job.experience_level,
      )
      
      # Role matching
      role_result = compute_role_score(
        preferred_roles=profile.get('preferred_roles', []) or [],
        job_title=job.title,
        job_description=job.description,
      )
      
      # Location matching
      location_result = compute_location_score(
        preferred_locations=profile.get('preferred_locations', []) or [],
        job_location=job.location,
        job_work_mode=job.work_mode,
      )
      
      # Education matching
      education_result = compute_education_score(
        resume_education=resume_data.get('education', []) or [],
        user_education=profile.get('education'),
        job_education_requirements=job.required_skills,  # Using skills as proxy for now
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
      
      # Serialize job
      from app.repositories.job_repository import serialize_job
      job_data = serialize_job(job, include_description=False)
      
      matched_jobs.append({
        **job_data,
        'match_score': final_score,
        'match_category': 'Good Match'
        if breakdown.total_applicable_weight > 0
        and final_score / breakdown.total_applicable_weight * 100 >= 50
        else 'Fair Match',
        'reasons': reasons,
        'breakdown': {
          'skills': {
            'score': breakdown.skills.score,
            'matched': breakdown.skills.matched,
            'missing': breakdown.skills.missing,
          },
          'experience': {
            'score': breakdown.experience.score,
          },
          'role': {
            'score': breakdown.role.score,
            'matched': breakdown.role.matched,
          },
          'location': {
            'score': breakdown.location.score,
          },
          'education': {
            'score': breakdown.education.score,
          },
        }
      })
    
    # Sort by match score descending
    matched_jobs.sort(key=lambda x: x['match_score'], reverse=True)
    
    # Return paginated results
    page = 1
    limit = 12
    page_items = matched_jobs[(page-1)*limit:page*limit]
    total_pages = max(1, (len(matched_jobs) + limit - 1) // limit)
    
    return success_response(
      data={
        'items': page_items,
        'total': len(matched_jobs),
        'total_pages': total_pages,
        'page': page,
      },
      message=f'Found {len(matched_jobs)} recommended jobs',
    )
    
  except Exception as e:
    return error_response(
      message='Error generating job recommendations',
      code='MATCHING_ERROR',
      status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
