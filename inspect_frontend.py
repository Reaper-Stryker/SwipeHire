"""Inspect current frontend structure for matching integration."""
import os

# Check frontend directory structure
frontend_dir = r"d:\Projects\Mini-Project\frontend"
print("Frontend directory structure:")
print(f"  {frontend_dir}")

src_dir = os.path.join(frontend_dir, "src")
print(f"\n_src_ directory:")
print(f"  {src_dir}")

pages_dir = os.path.join(src_dir, "pages")
print(f"\n_pages_ directory:")
if os.path.exists(pages_dir):
    for f in sorted(os.listdir(pages_dir)):
        size = os.path.getsize(os.path.join(pages_dir, f))
        print(f"  {f} ({size} bytes)")
else:
    print("  (not found)")

services_dir = os.path.join(src_dir, "services")
print(f"\n_services_ directory:")
if os.path.exists(services_dir):
    for f in sorted(os.listdir(services_dir)):
        print(f"  {f}")
else:
    print("  (not found)")

test_dir = os.path.join(src_dir, "test")
print(f"\n_test_ directory:")
if os.path.exists(test_dir):
    for f in sorted(os.listdir(test_dir)):
        print(f"  {f}")
else:
    print("  (not found)")
