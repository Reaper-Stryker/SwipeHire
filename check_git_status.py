"""Check current git status and branch."""
import subprocess
import os

os.chdir(r"d:\Projects\Mini-Project")

# Get current branch
result = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True
)
print(f"Current branch: {result.stdout.strip()}")

# Get status
result2 = subprocess.run(
    ["git", "status"],
    capture_output=True, text=True
)
print(f"\nGit status:\n{result2.stdout}")

# Check if on m5-ai-job-matching branch
if "m5-ai-job-matching" in result.stdout:
    print("\n✓ On m5-ai-job-matching branch")
else:
    print("\n! Not on m5-ai-job-matching branch")

# Check for uncommitted changes
if "changes not staged" in result2.stdout.lower() or "modified:" in result2.stdout:
    print("✓ There are uncommitted changes")
else:
    print("✓ Working tree is clean")
