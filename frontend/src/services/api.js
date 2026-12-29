import axios from 'axios';

export const TOKEN_STORAGE_KEY = 'swipehire_token';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

let onUnauthorizedHandler = null;

export function setUnauthorizedHandler(handler) {
  onUnauthorizedHandler = handler;
}

// Attach JWT token when available
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(TOKEN_STORAGE_KEY);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Clear stale tokens when protected endpoints respond with 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const url = error.config?.url || '';
    const isAuthAttempt =
      url.includes('/auth/login') || url.includes('/auth/register');

    if (status === 401 && !isAuthAttempt) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      if (typeof onUnauthorizedHandler === 'function') {
        onUnauthorizedHandler();
      }
    }
    return Promise.reject(error);
  }
);

export const swipeService = {
  list: () => api.get('/swipes'),
  record: (jobId, direction) =>
    api.post('/swipes', { job_id: jobId, direction }),
  undo: (jobId) => api.delete(`/swipes/${jobId}`),
  getSummary: () => api.get('/swipes/summary'),
};

export const matchingService = {
  recommended: (params = {}, config = {}) =>
    api.get('/matching/recommended', { params, ...config }),
};

export const applicationsService = {
  list: (config = {}) => api.get('/applications', config),
  create: (payload) => api.post('/applications', payload),
  update: (applicationId, payload) =>
    api.patch(`/applications/${applicationId}`, payload),
};

export const healthService = {
  check: () => api.get('/health'),
};

export const authService = {
  register: (payload) => api.post('/auth/register', payload),
  login: (payload) => api.post('/auth/login', payload),
  me: () => api.get('/users/me'),
  updateMe: (payload) => api.put('/users/me', payload),
};

export const resumeService = {
  upload: (file, onUploadProgress) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/resume/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress,
    });
  },
  getMe: () => api.get('/resume/me'),
  getParsed: () => api.get('/resume/me/parsed'),
  deleteMe: () => api.delete('/resume/me'),
};

export const jobsService = {
  list: (params, config = {}) => api.get('/jobs', { params, ...config }),
  getById: (jobId, config = {}) => api.get(`/jobs/${jobId}`, config),
  getFilters: (config = {}) => api.get('/jobs/filters', config),
  getSources: (config = {}) => api.get('/jobs/sources', config),
};

export default api;
