"""Read frontend directory listing."""
import os

base = r"d:\Projects\Mini-Project\frontend"
if os.path.exists(base):
    print("Frontend exists")
    # List src directory
    src = os.path.join(base, "src")
    if os.path.exists(src):
        print(f"src exists, contents: {os.listdir(src)}")
    else:
        print("src not found")
else:
    print("Frontend not found")
