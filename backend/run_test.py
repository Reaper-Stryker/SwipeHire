"""Run the job pagination test to establish baseline."""
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", 
     "tests/test_hardening.py::test_db_level_job_pagination_sorting_and_multi_filters",
     "-xvs"],
    cwd="d:\\Projects\\Mini-Project\\backend",
    capture_output=True,
    text=True,
    timeout=120
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print(f"\nReturn code: {result.returncode}")
