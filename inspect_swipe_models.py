from sqlalchemy import inspect as sa_inspect
import os

# Walk through backend/app and list all models related to swipe
for root, dirs, files in os.walk('backend/app'):
    for f in files:
        if f.endswith('.py'):
            full = os.path.join(root, f)
            try:
                with open(full, 'r', errors='ignore') as fh:
                    content = fh.read()
                    if 'Swipe' in content or 'swipe' in content.lower():
                        print(f"=== {full} ===")
                        # Print first 30 lines
                        lines = content.split('\n')[:30]
                        for line in lines:
                            print(line)
                        print("---")
            except:
                pass
PYEOF