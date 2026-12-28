"""Inspect swipe models and existing implementation."""
import os

print("=" * 60)
print("INSPECTING: Swipe Models & APIs")
print("=" * 60)

# Check SwipeAction model
model_path = r"d:\Projects\Mini-Project\backend\app\models\swipe_action.py"
print(f"\n1. SwipeAction model: {model_path}")
if os.path.exists(model_path):
    with open(model_path, 'r') as f:
        content = f.read()
    # Print key parts
    import re
    # Find class definition
    match = re.search(r'class (\w+)\(', content)
    if match:
        print(f"   Class: {match.group(1)}")
    # Find fields
    match = re.search(r'user_id.*?action.*?direction', content, re.DOTALL)
    if match:
        print(f"   Fields snippet: {match.group()[:200]}")
else:
    print("   NOT FOUND")

# Check SwipeAction repository
repo_path = r"d:\Projects\Mini-Project\backend\app\repositories\swipe_repository.py"
print(f"\n2. Swipe repository: {repo_path}")
if os.path.exists(repo_path):
    with open(repo_path, 'r') as f:
        content = f.read()
    print(f"   File size: {len(content)} bytes")
    print(f"   Methods: { [m for m in dir(__import__('os'))] }")
else:
    print("   NOT FOUND - checking swipe in repositories")

# Check swipe in repositories directory
repo_dir = r"d:\Projects\Mini-Project\backend\app\repositories"
print(f"\n3. Repository files:")
if os.path.exists(repo_dir):
    for f in os.listdir(repo_dir):
        if f.endswith('.py') and 'swipe' in f.lower():
            print(f"   {f}")
        elif f.endswith('.py') and f not in ['__init__.py']:
            print(f"  (other: {f})")

# Check job model
job_model = r"d:\Projects\Mini-Project\backend\app\models\job.py"
print(f"\n4. Job model: {job_model}")
if os.path.exists(job_model):
    with open(job_model, 'r') as f:
        content = f.read()
    import re
    match = re.search(r'is_active.*?Boolean', content)
    if match:
        print(f"   is_active field present")
    match = re.search(r'experience_level.*?String', content)
    if match:
        print(f"   experience_level: {match.group()[:80]}")

# Check swipe endpoints
endpoint_path = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\swipes.py"
print(f"\n5. Swipe endpoints: {endpoint_path}")
if os.path.exists(endpoint_path):
    with open(endpoint_path, 'r') as f:
        content = f.read()
    print(f"   File size: {len(content)} bytes")
    # Print first 3 lines
    lines = content.split('\n')[:5]
    for line in lines:
        print(f"   {line}")
else:
    print("   NOT FOUND - checking if swipes are in router")

# Check router for swipes
router_path = r"d:\Projects\Mini-Project\backend\app\api\v1\router.py"
print(f"\n5. Router file: {router_path}")
if os.path.exists(router_path):
    with open(router_path, 'r') as f:
        content = f.read()
    if 'swipe' in content.lower():
        print("   ✓ 'swipe' found in router")
        for line in content.split('\n'):
            if 'swipe' in line.lower():
                print(f"   Line: {line.strip()}")
    else:
        print("   ✗ 'swipe' NOT found in router")

# Check existing swipe API in endpoints __init__
init_path = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\__init__.py"
print(f"\n6. Endpoints __init__: {init_path}")
if os.path.exists(init_path):
    with open(init_path, 'r') as f:
        content = f.read()
    if 'swipe' in content.lower():
        print("   ✓ 'swipe' found in endpoints __init__")
    else:
        print("   ✗ 'swipe' NOT found in endpoints __init__")

print("\n" + "=" * 60)
print("INSPECTION COMPLETE")
print("=" * 60)
