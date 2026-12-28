#!/usr/bin/env python3
import os

# Find SwipeAction model
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    if 'SwipeAction' in content or 'swipe_action' in content.lower():
                        print(full)
                        print('---first 200 chars---')
                        # Print first 200 chars
                        idx = content.find('class')
                        if idx >= 0:
                            print(content[:idx+200])
                        print('---')
            except:
                pass
PYEOF
"