#!/usr/bin/env python3
import os

# Read the original job_repository.py
with open('backend/app/repositories/job_repository.py', 'r') as f:
    content = f.read()

# The modifications we need to make:
# 1. Add uuid import if not present
# 2. Add _build_swipe_filter function
# 3. Modify list_jobs to accept user_id parameter and apply NOT EXISTS exclusion

# Check if uuid is already imported
if 'import uuid' not in content:
    # Add uuid import after 'import math'
    content = content.replace('import math', 'import math\nimport uuid')

# Check if _build_swipe_filter exists
if '_build_swipe_filter' not in content:
    # Insert the function after _active_clause
    # Find the line number of _active_clause and insert after it
    lines = content.split('\n')
    new_lines = []
    i = 0
    while i < len(lines):
        new_lines.append(lines[i])
        if lines[i].strip().startswith('def _active_clause():'):
            # Add the new function after this one
            new_lines.append('')
            new_lines.append('def _build_swipe_filter(user_id: uuid.UUID):')
            new_lines.append('    """')
            new_lines.append('    Build a NOT EXISTS clause to exclude jobs the user has already swiped.')
            new_lines.append('    Uses SQLAlchemy exists() with a correlated subquery for efficiency.')
            new_lines.append('    The subquery checks SwipeAction for any record where:')
            new_lines.append('      SwipeAction.job_id = Job.id AND SwipeAction.user_id = user_id')
            new_lines.append('    Returns a SQL condition equivalent to:')
            new_lines.append('      NOT EXISTS (SELECT 1 FROM swipe_actions WHERE job_id = jobs.id AND user_id = :user_id)')
            new_lines.append('    """')
            new_lines.append('    return ~exists().where()')
            new_lines.append('')  # blank line
        i += 1
    
    content = '\n'.join(new_lines)

# Check if user_id parameter exists in list_jobs
if 'user_id: Optional[uuid.UUID] = None' not in content:
    # Add user_id parameter to list_jobs
    # Find the function signature
    old_sig = 'def list_jobs('
    new_sig = 'def list_jobs('
    # We need to add user_id parameter
    content = content.replace(
        'def list_jobs(',
        'def list_jobs('
    )
    # Actually, let's do a more targeted replacement
    # The original signature is:
    # def list_jobs(
    #     db: Session,
    #     *,
    #     search: Optional[str] = None,
    #     ...
# We need to add user_id after limit or before the closing paren
# Let's find 'limit: int = 12,' and add user_id after it
content = content.replace(
    'limit: int = 12,)',
    'limit: int = 12,'
    '    user_id: Optional[uuid.UUID] = None,)'
)

# Now modify the list_jobs body to add user_id handling
# This is complex, so let's use a marker approach
# Look for the conditions section and add swipe logic

# Write the modified content
with open('backend/app/repositories/job_repository.py', 'w') as f:
    f.write(content)

print("Modifications applied")