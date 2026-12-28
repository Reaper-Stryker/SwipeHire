"""Verify matching backend endpoint exists and is properly configured."""
import os

# Check if matching endpoint file exists
path = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\matching.py"
if os.path.exists(path):
    print(f"✓ Backend matching endpoint file exists: {path}")
    size = os.path.getsize(path)
    print(f"  File size: {size} bytes")
else:
    print(f"✗ Backend matching endpoint file NOT found: {path}")

# Check if it's importable
import importlib.util
spec = importlib.util.spec_from_file_location("matching", path)
print(f"  Spec: {spec}")

# Check the endpoints __init__.py to see if matching is registered
endpoints_init = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\__init__.py"
if os.path.exists(endpoints_init):
    print(f"\n✓ Endpoints __init__.py exists")
    with open(endpoints_init, 'r') as f:
        content = f.read()
        if 'matching' in content:
            print("  ✓ 'matching' is referenced in endpoints __init__.py")
        else:
            print("  ✗ 'matching' NOT found in endpoints __init__.py")
else:
    print(f"\n✗ Endpoints __init__.py NOT found: {endpoints_init}")

# Check router.py to see if matching is registered
router_path = r"d:\Projects\Mini-Project\backend\app\api\v1\router.py"
if os.path.exists(router_path):
    print(f"\n✓ Router file exists: {router_path}")
    with open(router_path, 'r') as f:
        content = f.read()
        if 'matching' in content:
            print("  ✓ 'matching' is registered in router")
            # Find the line
            for line in content.split('\n'):
                if 'matching' in line.lower():
                    print(f"  Line: {line.strip()}")
        else:
            print("  ✗ 'matching' NOT found in router")
else:
    print(f"\n✗ Router file NOT found: {router_path}")
