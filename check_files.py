import os
os.chdir(r"d:\Projects\Mini-Project")

pages_dir = r"frontend\src\pages"
print("Files:", os.listdir(pages_dir) if os.path.exists(pages_dir) else "NOT FOUND")

jsx_files = [f for f in os.listdir(pages_dir) if f.endswith('.jsx')] if os.path.exists(pages_dir) else []
py_files = [f for f in os.listdir(pages_dir) if f.endswith('.py')]

print(f"\n.jsx files: {jsx_files}")
print(f".py files: {py_files}")

# Check specifically for recommended and swipe
for f in jsx_files + py_files:
    if 'recommended' in f or 'swipe' in f:
        print(f"FOUND: {f} ({os.path.getsize(os.path.join(pages_dir, f))} bytes)")
