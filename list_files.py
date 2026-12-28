"""Check what files exist in frontend pages."""
import os

pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
print("Files in pages directory:")
if os.path.exists(pages_dir):
    files = os.listdir(pages_dir)
    for f in sorted(files):
        path = os.path.join(pages_dir, f)
        if os.path.isfile(path):
            print(f"  {f} ({os.path.getsize(path)} bytes)")
        else:
            print(f"  {f} (directory)")
else:
    print(f"Directory not found: {pages_dir}")

# Also check for.jsx and .py extensions specifically
print("\n.jsx files:")
for f in os.listdir(pages_dir) if os.path.exists(pages_dir) else []:
    if f.endswith('.jsx'):
        path = os.path.join(pages_dir, f)
        print(f"  {f} ({os.path.getsize(path)} bytes)")

print("\n.py files:")
for f in os.listdir(pages_dir) if os.path.exists(pages_dir) else []:
    if f.endswith('.py'):
        path = os.path.join(pages_dir, f)
        print(f"  {f} ({os.path.getsize(path)} bytes)")
