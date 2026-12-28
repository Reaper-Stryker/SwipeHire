#!/usr/bin/env python3
import os

# Read the swipe endpoint
with open('backend/app/api/v1/endpoints/swipes.py') as f:
    content = f.read()
print("Swipe endpoint content:")
print(content)