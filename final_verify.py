"""Verify matching engine files exist and are properly structured."""
import os
import sys

print("=" * 60)
print("VERIFICATION: Matching Engine Files")
print("=" * 60)

base = r"d:\Projects\Mini-Project\ai_engine\matching"
all_ok = True

# Check directory exists
if os.path.exists(base):
    print(f"\n✓ Matching directory exists: {base}")
else:
    print(f"\n✗ Matching directory NOT found: {base}")
    all_ok = False
    sys.exit(1)

# Check required files
required_files = [
    "__init__.py",
    "skills.py",
    "scoring.py",
]

for f in required_files:
    path = os.path.join(base, f)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"✓ {f} ({size} bytes)")
    else:
        print(f"✗ {f} NOT found")
        all_ok = False

# Check test file
test_path = os.path.join(base, "tests", "test_matching.py")
if os.path.exists(test_path):
    size = os.path.getsize(test_path)
    print(f"✓ tests/test_matching.py ({size} bytes)")
else:
    print(f"✗ tests/test_matching.py NOT found")
    all_ok = False

# Check backend matching endpoint
be_path = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\matching.py"
if os.path.exists(be_path):
    size = os.path.getsize(be_path)
    print(f"\n✓ backend matching endpoint ({size} bytes)")
else:
    print(f"\n✗ backend matching endpoint NOT found")
    all_ok = False

# Check if endpoints are registered in router
router_path = r"d:\Projects\Mini-Project\backend\app\api\v1\router.py"
if os.path.exists(router_path):
    with open(router_path, 'r') as f:
        content = f.read()
    if "matching" in content.lower():
        print("✓ Matching registered in router.py")
    else:
        print("✗ Matching NOT registered in router.py")
        all_ok = False

# Check frontend api service
fe_api = r"d:\Projects\Mini-Project\frontend\src\services\api.js"
if os.path.exists(fe_api):
    with open(fe_api, 'r') as f:
        content = f.read()
    if "recommended" in content:
        print("✓ Frontend api.js has recommended endpoint")
    else:
        print("✗ Frontend api.js missing recommended endpoint")
        all_ok = False

# Check frontend recommended page
fe_page = r"d:\Projects\Mini-Project\frontend\src\pages\recommended_jobs.py"
if os.path.exists(fe_page):
    print("✓ Frontend recommended_jobs.py exists")
else:
    print("✗ Frontend recommended_jobs.py NOT found")
    all_ok = False

print("\n" + "=" * 60)
print(f"OVERALL: {'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED'}")
print("=" * 60)
