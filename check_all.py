"""Check actual file situation."""
import os

pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
all_files = os.listdir(pages_dir) if os.path.exists(pages_dir) else []

print("All files in pages directory:")
for f in all_files:
    path = os.path.join(pages_dir, f)
    is_file = os.path.isfile(path)
    size = os.path.getsize(path) if is_file else 0
    print(f"  {f} ({'file' if is_file else 'dir'}) ({size} bytes)")

# Check for the specific files mentioned in the task
target_files = ['recommended_jobs', 'swipe_jobs']
for target in target_files:
    for ext in ['.jsx', '.py', '.js']:
        if f"{target}{ext}" in all_files:
            path = os.path.join(pages_dir, f"{target}{ext}")
            print(f"\n{target}{ext} EXISTS")
            with open(path, 'r') as f:
                content = f.read()
                print(f"  First line: {content.split(chr(10))[0][:80]}")
                print(f"  Size: {len(content)} chars")
        else:
            print(f"\n{target}{ext} NOT found")
