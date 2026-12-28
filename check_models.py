#!/usr/bin/env python3
import subprocess
result = subprocess.run(
    ['powershell', '-nop', '-c', 'Get-ChildItem -Path "backend/app/models" -Recurse -File -Filter "*.py"'],
    capture_output=True, text=True, cwd='.'
)
print('STDOUT:', result.stdout[:1000])
print('STDERR:', result.stderr[:1000])
PYEOF
"