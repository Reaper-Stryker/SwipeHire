"""Create m6-swipe-discovery branch and verify git state."""
import subprocess
import os

os.chdir(r"d:\Projects\Mini-Project")

# First, check current state
result1 = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True
)
print(f"Current: {result1.stdout.strip()}")

# Check if m5 branch exists
result2 = subprocess.run(
    ["git", "branch", "-a", "--contains", "m5-ai-job-matching"],
    capture_output=True, text=True
)
print(f"m5 branch: {result2.stdout[:200]}")

# Create m6 branch from current position
result3 = subprocess.run(
    ["git", "checkout", "-b", "m6-swipe-discovery"],
    capture_output=True, text=True
)
print(f"\nCreated m6-swipe-discovery: {result3.stdout}")

# Verify
result4 = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True
)
print(f"\nNow on: {result4.stdout.strip()}")

# Check git diff to see what changes we're preserving
result4 = subprocess.run(
    ["git", "diff", "--stat"],
    capture_output=True, text=True
)
print(f"\nChanges to preserve:\n{result4.stdout}")
