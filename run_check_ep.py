"""Execute swipe endpoint check."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\check_swipe_ep.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project'
)

print("STDOUT:", result.stdout)
print("\nSTDERR:", result.stderr[:500] if result.stderr else "")
print("\nReturn code:", result.returncode)
