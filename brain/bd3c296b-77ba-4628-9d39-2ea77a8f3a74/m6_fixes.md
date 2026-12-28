# M6 Fixes Summary

## Changes Made

### 1. Fixed `_build_swipe_filter()` in `backend/app/repositories/job_repository.py`
- The function previously had an empty `~exists().where()` clause
- Now properly excludes jobs the user has already swiped using:
  ```python
  return ~exists().where(
      SwipeAction.user_id == user_id,
      SwipeAction.job_id == Job.id,
  )
  ```
- Added import for `SwipeAction` model

### 2. Fixed count query swipe exclusion in `backend/app/repositories/job_repository.py`
- The count query previously had incomplete logic `if swipe_cond is not None and isinstance(swipe_cond, bool): pass`
- Now properly applies swipe filter: `if swipe_cond is not None: count_stmt = count_stmt.where(swipe_cond)`

### 3. Integrated `user_id` into `matching.py` recommendations
- Modified `get_recommended_jobs()` to pass `user_id=current_user.id` to `list_jobs()`
- This ensures swipe exclusion is applied to recommended jobs
- Jobs the user has already liked or passed are now excluded from the recommendation queue

## How It Works

The swipe exclusion now works as follows:
1. When a user visits the Recommended Jobs page, `get_recommended_jobs()` calls `list_jobs()` with their `user_id`
2. `list_jobs()` builds a `NOT EXISTS` subquery that checks if there's already a swipe action from this user on each job
3. Jobs with existing swipe actions are excluded from both the results and the count
4. The user sees only jobs they haven't interacted with yet, creating a fresh swipe experience

## Files Modified
- `backend/app/repositories/job_repository.py` - Fixed swipe filter and count query
- `backend/app/api/v1/endpoints/matching.py` - Passes user_id to list_jobs

## Verification Steps
1. Ensure PostgreSQL/SQLite database is accessible
2. Run the test suite: `python -m pytest`
3. Run frontend build: `npm run build`
4. Start development server and test the complete workflow