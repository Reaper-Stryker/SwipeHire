"""Execute branch creation and verification."""
import subprocess
import sys

# First create the branch
result1 = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\create_m6.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project'
)

print("=" * 60)
print("STEP 1: Branch creation")
print("=" * 60)
print(result1.stdout)
if result1.stderr:
    print("STDERR:", result1.stderr[:300])

if "created" in result1.stdout.lower() or "Switched" in result1.stdout:
    # Now verify
    result2 = subprocess.run(
        [sys.executable, r'd:\Projects\Mini-Project\run_check.py'],
        capture_output=True,
        text=True,
        cwd=r'd:\Projects\Mini-Project'
    )
    print("\n" + "=" * 60)
    print("STEP 2: Verification")
    print("=" * 60)
    print(result2.stdout)
    if result2.stderr:
        print("STDERR:", result2.stderr[:300])