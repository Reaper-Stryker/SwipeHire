"""List matching engine files."""
import os

base = r"d:\Projects\Mini-Project\ai_engine\matching"
if os.path.exists(base):
    print("Files in matching directory:")
    for f in sorted(os.listdir(base)):
        size = os.path.getsize(os.path.join(base, f))
        print(f"  {f} ({size} bytes)")
else:
    print(f"Directory not found: {base}")
