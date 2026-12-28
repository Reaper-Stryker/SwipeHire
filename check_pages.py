"""Simple file inspection."""
import os

pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
print("Files in pages directory:")
if os.path.exists(pages_dir):
    for f in sorted(os.listdir(pages_dir)):
        path = os.path.join(pages_dir, f)
        if os.path.isfile(path):
            print(f"  {f} ({os.path.getsize(path)} bytes)")
        else:
            print(f"  {f} (directory)")
else:
    print(f"Directory not found: {pages_dir}")
