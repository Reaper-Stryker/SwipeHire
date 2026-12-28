"""Run all matching-related tests."""
import subprocess
import sys

# Run matching unit tests
result1 = subprocess.run(
    [sys.executable, "-m", "pytest", 
     "ai_engine/matching/tests/test_matching.py",
     "-v"],
    capture_output=True,
    text=True,
    cwd=r"d:\Projects\Mini-Project\backend",
    timeout=60
)

print("=" * 60)
print("MATCHING UNIT TESTS")
print("=" * 60)
print(result1.stdout)
if result1.stderr:
    print("\nSTDERR:")
    print(result1.stderr)
print(f"\nReturn code: {result1.returncode}")

# Run any other relevant tests
result2 = subprocess.run(
    [sys.executable, "-m", "pytest", 
     "tests/test_hardening.py",
     "-v", "--tb=short"],
    capture_output=True,
    text=True,
    cwd=r"d:\Projects\Mini-Project\backend",
    timeout=120
)

print("\n" + "=" * 60)
print("HARDENING TESTS (M3/M4)")
print("=" * 60)
print(result2.stdout[-2000:] if len(result2.stdout) > 2000 else result2.stdout)
if result2.stderr:
    print("\nSTDERR:")
    print(result2.stderr[:500])
print(f"\nReturn code: {result2.returncode}")
