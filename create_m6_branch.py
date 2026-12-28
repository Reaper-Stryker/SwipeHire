"""Create m6-swipe-discovery branch."""
import subprocess
import os

os.chdir(r"d:\Projects\Mini-Project")

# Create m6-swipe-discovery branch from current position
result = subprocess.run(
    ["git", "checkout", "-b", "m6-swipe-discovery"],
    capture_output=True, text=True
)

print("Branch creation result:")
print(f"stdout: {result.stdout}")
print(f"stderr: {result.stderr}")

# Verify we're on the right branch
result2 = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True
)
print(f"\nCurrent branch: {result2.stdout.strip()}")