import subprocess
result = subprocess.run(
    ['powershell', '-nop', '-c', 'Select-String "SwipeAction\|swipe_action" "backend/app/repositories/job_repository.py"'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
PYEOF