"""Check existing swipe endpoints."""
import os

# Read the swipe endpoints file
path = r"d:\Projects\Mini-Project\backend\app\api\v1\endpoints\swipes.py"
if os.path.exists(path):
    with open(path, 'r') as f:
        content = f.read()
    print("Swipe endpoints file exists!")
    print(f"File size: {len(content)} bytes")
    # Print the full content
    print("\n--- FULL CONTENT ---")
    print(content)
else:
    print("Swipe endpoints file NOT found")
