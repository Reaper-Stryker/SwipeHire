import subprocess
result = subprocess.run(
    ['powershell', '-nop', '-c', 'Select-String -Path "backend/app/api/v1/endpoints/swipes.py" -Pattern "SwipeAction|swipe_action|SwipeCreate|SwipeSchema"'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
PYEOF