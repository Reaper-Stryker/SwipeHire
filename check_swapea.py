import subprocess
result = subprocess.run(
    ['powershell', '-nop', '-c', 'Select-String -Path "backend/app/models" -Recurse -Pattern "SwipeAction"'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
PYEOF