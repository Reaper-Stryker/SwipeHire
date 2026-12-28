"""Check current git branch and set up M5 branch."""
import subprocess
import os

# Change to backend directory
os.chdir("d:\\Projects\\Mini-Project")

# Get current branch
result = subprocess.run(
    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
    capture_output=True, text=True,
    cwd="d:\\Projects\\Mini-Project"
)
print(f"Current branch: {result.stdout.strip()}")

# Check current branch via status
result2 = subprocess.run(
    ["git", "status"],
    capture_output=True, text=True,
    cwd="d:\\Projects\\Mini-Project"
)
print(f"Git status output: {result2.stdout[:200]}...")

# Create m5-ai-job-matching branch
result3 = subprocess.run(
    ["git", "checkout", "-b", "m5-ai-job-matching"],
    capture_output=True, text=True,
    cwd="d:\\Projects\\Mini-Project"
)
print(f"Branch creation: {result3.stdout}")
print(f"Branch creation stderr: {result3.stderr}")
