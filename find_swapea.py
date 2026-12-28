import subprocess
result = subprocess.run(
    ['grep', '-r', 'SwipeAction', 'backend/app/'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
PYEOF