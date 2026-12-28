"""Check frontend package.json for dev server config."""
import subprocess
import json

result = subprocess.run(
    ["cmd", "/c", "cd d:\Projects\Mini-Project\frontend && type package.json"],
    capture_output=True,
    text=True,
    timeout=10
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
