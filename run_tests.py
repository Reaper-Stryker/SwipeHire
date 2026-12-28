"""Run verification script."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, r'd:\Projects\Mini-Project\run_tests_full.py'],
    capture_output=True,
    text=True,
    cwd=r'd:\Projects\Mini-Project\backend',
    timeout=180
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print(f"\nReturn code: {result.returncode}")
