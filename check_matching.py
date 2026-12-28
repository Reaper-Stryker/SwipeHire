#!/usr/bin/env python3
import os

# Read the matching endpoint
with open('backend/app/api/v1/endpoints/matching.py') as f:
    content = f.read()
print("Matching endpoint (first 3000 chars):")
print(content[:3000])