"""List frontend pages directory."""
import os

pages_dir = r"d:\Projects\Mini-Project\frontend\src\pages"
print(f"Directory: {pages_dir}")
print(f"Exists: {os.path.exists(pages_dir)}")

if os.path.exists(pages_dir):
    print("\nContents:")
    for item in sorted(os.listdir(pages_dir)):
        item_path = os.path.join(pages_dir, item)
        if os.path.isfile(item_path):
            size = os.path.getsize(item_path)
            print(f"  FILE: {item} ({size} bytes)")
        elif os.path.isdir(item_path):
            print(f"  DIR:   {item}")
else:
    print("Directory does not exist")
