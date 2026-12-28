"""Execute swipe inspection and show results."""
import subprocess
import sys

# First create the inspection script output
result = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\inspect_swipe.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project'
)

print("=" * 60)
print("SWIPE INSPECTION RESULTS")
print("=" * 60)
print(result.stdout)
if result.stderr:
    print("\nSTDERR:", result.stderr[:500])
print(f"\nReturn code: {result.returncode}")
