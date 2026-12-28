from backend.app.repositories.job_repository import _build_swipe_filter, list_jobs
print("Swipe exclusion functions importable")
print("_build_swipe_filter exists:", callable(_build_swipe_filter))
print("list_jobs has user_id param:", 'user_id' in str(inspect.signature(list_jobs)))