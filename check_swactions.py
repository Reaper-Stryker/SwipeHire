import os

results = []
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    if 'class SwipeAction' in content:
                        results.append(full)
                        print(f"Found SwipeAction model: {full}")
            except:
                pass

if not results:
    print("No SwipeAction model found as a class")
    # Check if it's imported from elsewhere
    for root, dirs, files in os.walk('backend/app'):
        for f in files:
            if f.endswith('.py'):
                full = os.path.join(root, f)
                try:
                    with open(full, 'r', errors='ignore') as fh:
                        content = fh.read()
                        if 'SwipeAction' in content:
                            results.append(full)
                except:
                    pass
    if not results:
        print("SwipeAction referenced but model class not found - may be imported")
PYEOF