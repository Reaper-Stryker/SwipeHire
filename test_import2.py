import subprocess
result = subprocess.run(
    ['powershell', '-nop', '-c', 'import sys; sys.path.insert(0, "backend/app/api/v1/endpoints"); from swipes import router; print("OK")'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
PYEOF