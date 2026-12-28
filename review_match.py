"""Read matching engine files for review."""
import os

base = r"d:\Projects\Mini-Project\ai_engine\matching"
if os.path.exists(base):
    for f in sorted(os.listdir(base)):
        path = os.path.join(base, f)
        print(f"\n=== {f} ===")
        with open(path, 'r') as fh:
            content = fh.read()
            # Print first 5 lines
            lines = content.split('\n')[:5]
            for line in lines:
                print(f"  {line}")
            print(f"  ... (total {len(content)} chars)")
else:
    print(f"Directory not found: {base}")
