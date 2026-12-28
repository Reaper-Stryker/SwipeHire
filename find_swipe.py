import os

# Find all Python files in backend/app and look for swipe-related content
results = []
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    lower = content.lower()
                    if 'swipe' in lower or 'swipeaction' in lower:
                        results.append(full)
            except:
                pass

for r in results:
    print(r)
    print('---')