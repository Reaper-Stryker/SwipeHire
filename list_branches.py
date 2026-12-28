"""List git branches using Python."""
import subprocess
import os

os.chdir(r"d:\Projects\Mini-Project")

result = subprocess.run(
    ["git", "branch", "-a"],
    capture_output=True, text=True
)

print("Git branches:")
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr)
