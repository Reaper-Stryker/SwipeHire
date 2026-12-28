"""List branches and check swipe model status."""
import subprocess
import os

os.chdir(r"d:\Projects\Mini-Project")

# List branches
result = subprocess.run(
    ["git", "branch", "-a"],
    capture_output=True, text=True
)

print("=" * 60)
print("GIT BRANCHES")
print("=" * 60)
print(result.stdout)

# Check swipe model
print("\n" + "=" * 60)
print("SWIPE ACTION MODEL")
print("=" * 60)
swipe_model = r"d:\Projects\Mini-Project\backend\app\models\swipe_action.py"
if os.path.exists(swipe_model):
    with open(swipe_model, 'r') as f:
        content = f.read()
    print(f"File exists: {swipe_model}")
    # Print first 20 lines
    for i, line in enumerate(content.split('\n')[:20]):
        print(f"  {i+1}: {line}")
else:
    print(f"File NOT found: {swipe_model}")

# Check if swipes are in the router
print("\n" + "=" * 60)
print("ROUTER CHECK")
print("=" * 60)
router_path = r"d:\Projects\Mini-Project\backend\app\api\v1\router.py"
if os.path.exists(router_path):
    with open(router_path, 'r') as f:
        content = f.read()
    if 'swipe' in content.lower():
        print("✓ 'swipe' found in router.py")
        # Find the lines
        for i, line in enumerate(content.split('\n')):
            if 'swipe' in line.lower():
                print(f"  Line {i+1}: {line.strip()}")
    else:
        print("✗ 'swipe' NOT found in router.py")