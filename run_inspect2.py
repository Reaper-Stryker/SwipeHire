"""Execute swipe inspection."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\inspect_swipe.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project'
)

print("STDOUT:", result.stdout)
print("\nSTDERR:", result.stderr[:1000] if result.stderr else "")
print("\nReturn code:", result.returncode)
