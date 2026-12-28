"""Check file extensions in frontend pages."""
import os

pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
print("Checking frontend pages directory...")

if os.path.exists(pages_dir):
    all_files = os.listdir(pages_dir)
    jsx_files = [f for f in all_files if f.endswith('.jsx')]
    py_files = [f for f in all_files if f.endswith('.py')]
    other_files = [f for f in all_files if not f.endswith(('.jsx', '.py'))]
    
    print(f".jsx files: {jsx_files}")
    print(f".py files: {py_files}")
    print(f"Other files: {other_files}")
    
    # Check recommended_jobs specifically
    print(f"\nrecommended_jobs.jsx exists: {'recommended_jobs.jsx' in jsx_files}")
    print(f"recommended_jobs.py exists: {'recommended_jobs.py' in py_files}")
    
    # Check swipe_jobs
    print(f"swipe_jobs.jsx exists: {'swipe_jobs.jsx' in jsx_files}")
    print(f"swipe_jobs.py exists: {'swipe_jobs.py' in py_files}")
else:
    print(f"Directory not found: {pages_dir}")
