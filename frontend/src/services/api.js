import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle token expiration
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// Auth
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
};

// Chat
export const chatAPI = {
  send: (data) => api.post('/chat', data),
  history: () => api.get('/chat/history'),
  getConversation: (id) => api.get(`/chat/${id}`),
  deleteConversation: (id) => api.delete(`/chat/${id}`),
};

// Admin
export const adminAPI = {
  dashboard: () => api.get('/admin/dashboard'),
  settings: () => api.get('/admin/settings'),

  // Users
  users: (params) => api.get('/admin/users', { params }),
  updateUser: (id, data) => api.patch(`/admin/users/${id}`, data),
  deleteUser: (id) => api.delete(`/admin/users/${id}`),

  // Knowledge
  knowledge: (params) => api.get('/admin/knowledge', { params }),
  createKnowledge: (data) => api.post('/admin/knowledge', data),
  updateKnowledge: (id, data) => api.patch(`/admin/knowledge/${id}`, data),
  deleteKnowledge: (id) => api.delete(`/admin/knowledge/${id}`),

  // Documents
  uploadDocument: (formData) => api.post('/admin/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),

  // Crawler
  startCrawler: () => api.post('/admin/crawler/start'),
  stopCrawler: () => api.post('/admin/crawler/stop'),
  crawlerStatus: () => api.get('/admin/crawler/status'),
  reindex: () => api.post('/admin/crawler/reindex'),

  // Analytics
  analytics: () => api.get('/admin/analytics'),

  // Unanswered
  unanswered: (params) => api.get('/admin/unanswered', { params }),
  updateUnanswered: (id, data) => api.patch(`/admin/unanswered/${id}`, data),

  // Activity logs
  activityLogs: (params) => api.get('/admin/activity-logs', { params }),
};

// Health
export const healthAPI = {
  check: () => api.get('/health'),
};
