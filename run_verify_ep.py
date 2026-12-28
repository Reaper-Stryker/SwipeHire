"""Run endpoint verification."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\run_verify_endpoints.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project'
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print(f"\nReturn code: {result.returncode}")
