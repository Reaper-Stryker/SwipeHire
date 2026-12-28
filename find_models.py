#!/usr/bin/env python3
import os

# List all Python files and look for SwipeAction or swipe
results = []
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    lower = content.lower()
                    if 'swipe' in lower:
                        results.append(full)
            except:
                pass

for r in results:
    print(r)
    print('---')
PYEOF