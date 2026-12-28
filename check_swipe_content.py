import os

# List all Python files and look for SwipeAction or swipe_action
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    if 'SwipeAction' in content or 'swipe_action' in content.lower() or 'swipe' in content.lower():
                        print(f"=== {full} ===")
                        print(content[:200])
                        print("---")
            except:
                pass
PYEOF