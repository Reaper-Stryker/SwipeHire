"""Inspect repository state and file structure."""
import os
import subprocess
import sys

os.chdir(r"d:\Projects\Mini-Project")

print("=" * 60)
print("REPOSITORY STATE CHECK")
print("=" * 60)

# Current branch
result = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True
)
print(f"\nCurrent branch: {result.stdout.strip()}")

# List all branches
result2 = subprocess.run(
    ["git", "branch", "-a"],
    capture_output=True, text=True
)
print(f"\nAll branches:\n{result2.stdout}")

# Check working tree status
result3 = subprocess.run(
    ["git", "status"],
    capture_output=True, text=True
)
print(f"\nWorking tree status:\n{result3.stdout}")

# Check for .jsx files in frontend pages
print("\n" + "=" * 60)
print("FRONTEND PAGES (.jsx, .tsx)")
print("=" * 60)
pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
if os.path.exists(pages_dir):
    for f in sorted(os.listdir(pages_dir)):
        if f.endswith(('.jsx', '.tsx', '.js', '.ts')):
            path = os.path.join(pages_dir, f)
            size = os.path.getsize(path)
            print(f"  {f} ({size} bytes)")
else:
    print(f"Pages directory not found: {pages_dir}")

# Check React Router config
print("\n" + "=" * 60)
print("REACT ROUTER CONFIG")
print("=" * 60)
router_path = r"d:\Projects\Mini-Project\frontend\src\App.jsx"
if os.path.exists(path := r"d:\Projects\Mini-Project\frontend\src\App.jsx"):
    with open(path, 'r') as f:
        content = f.read()
    # Find Route components
    import re
    routes = re.findall(r'<Route[^>]*path="([^"]*)"', content)
    print(f"Routes found: {routes}")
    # Check for swipe/recommended routes
    if 'swipe' in content.lower():
        print("✓ 'swipe' route found")
    if 'recommended' in content.lower():
        print("✓ 'recommended' route found")

# Check swipe API
print("\n" + "=" * 60)
print("SWIPE API ENDPOINTS")
print("=" * 60)
swipe_ep = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\swipes.py"
if os.path.exists(swipe_ep):
    with open(swipe_ep, 'r') as f:
        content = f.read()
    print(f"Swipe endpoints file: {swipe_ep} ({len(content)} bytes)")
    # Print first 3 lines
    lines = content.split('\n')[:5]
    for line in lines:
        print(f"  {line}")
else:
    print(f"Swipe endpoints NOT found: {swipe_ep}")

# Check M5 recommended jobs
print("\n" + "=" * 60)
print("M5 RECOMMENDED JOBS")
print("=" * 60)
rec_path = r"d:\Projects\Mini-Project\frontend\src\pages\recommended_jobs.jsx"
if os.path.exists(rec_path):
    with open(rec_path, 'r') as f:
        content = f.read()
    print(f"recommended_jobs.jsx exists ({len(content)} bytes)")
    # Print first 5 lines
    lines = content.split('\n')[:5]
    for line in lines:
        print(f"  {lines.index(line)+1}: {line}")
else:
    # Check .py files
    rec_py = r"d:\Projects\Mini-Project\frontend\src\pages\recommended_jobs.py"
    if os.path.exists(rec_py):
        with open(rec_py, 'r') as f:
            content = f.read()
        print(f"recommended_jobs.py exists ({len(content)} bytes)")
        lines = content.split('\n')[:5]
        for line in lines:
            print(f"  {lines.index(line)+1}: {line}")
    else:
        print("recommended_jobs.py NOT found either")

# Check swipe API schema
print("\n" + "=" * 60)
print("SWIPE API SCHEMA")
print("=" * 60)
swipe_r = r"d:\Projects\Mini-Project\backend\tests\test_swipe.py" if os.path.exists(r"d:\Projects\Mini-Project\backend\tests\test_swipe.py") else "NOT FOUND"
print(f"Swipe test file: {swipe_r}")

# Check SwipeAction model
print("\n" + "=" * 60)
print("SWIPEACTION MODEL")
print("=" * 60)
swipe_model = r"d:\Projects\Mini-Project\backend\app\models\swipe_action.py"
if os.path.exists(swipe_model):
    with open(swipe_model, 'r') as f:
        content = f.read()
    print(f"SwipeAction model ({len(content)} bytes)")
    # Print first 30 lines
    for i, line in enumerate(content.split('\n')[:30]):
        print(f"  {i+1}: {line}")
else:
    print(f"NOT found at {swipe_model}")
    # Check other locations
    for root, dirs, files in os.walk(r"d:\Projects\Mini-Project\backend\app\models"):
        for f in files:
            if 'swipe' in f.lower():
                path = os.path.join(root, f)
                print(f"Found: {path}")
