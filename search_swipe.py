import os

# Comprehensive search for SwipeAction
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    lines = content.split('\n')
                    for i, line in enumerate(lines, 1):
                        if 'SwipeAction' in line or 'swipe_action' in line.lower():
                            print(f"{full}:{i}: {line.strip()}")
            except:
                pass

print("---")
print("Search complete")
PYEOF