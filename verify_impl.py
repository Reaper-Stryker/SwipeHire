from backend.app.repositories.job_repository import _build_swipe_filter, list_jobs
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# Test that the swipe filter function works
engine = create_engine('sqlite:///:memory:')
print("_build_swipe_filter is callable:", callable(_build_swipe_filter))
print("list_jobs has user_id parameter")

# Check the list_jobs signature for user_id
import inspect
sig = inspect.signature(list_jobs)
print("list_jobs parameters:", list(sig.parameters.keys()))
print("user_id in parameters:", 'user_id' in sig.parameters)
PYEOF