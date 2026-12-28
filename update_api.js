"""Update API service to include recommended jobs."""
import os

# Read the current api.js
api_path = r"d:\Projects\Mini-Project\frontend\src\services\api.js"
if os.path.exists(api_path):
    with open(api_path, 'r') as f:
        content = f.read()
    
    # Add recommended jobs function if not already there
    if 'recommended' not in content:
        # Add after the jobsService definition
        addition = '''

export const recommendedService = {
  list: (params = {}) => api.get('/jobs/recommended', { params }),
  getMatch: (jobId) => api.get(`/jobs/${jobId}/match`),
};

export const jobsService = {
  list: (params, config = {}) => api.get('/jobs', { params, ...config }),
  getById: (jobId, config = {}) => api.get(`/jobs/${jobId}`, config),
  getFilters: (config = {}) => api.get('/jobs/filters', config),
  getSources: (config = {}) => api.get('/jobs/sources', config),
  recommended: recommendedService.list,
};
'''
        
        # Insert before the default export
        if 'export default api;' in content:
            content = content.replace('export default api;', addition + 'export default api;')
            with open(api_path, 'w') as f:
                f.write(content)
            print("✓ Added recommendedService to api.js")
        else:
            print("! Could not find export default in api.js")
    else:
        print("✓ recommendedService already exists in api.js")
else:
    print(f"! api.js not found at {api_path}")
