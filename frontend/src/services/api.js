import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || '/api';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 30000,
});

// Request interceptor: inject JWT Bearer token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('trustshield_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: handle 401 unauthorized
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Clear token if invalid or expired
      if (localStorage.getItem('trustshield_token')) {
        localStorage.removeItem('trustshield_token');
        localStorage.removeItem('trustshield_user');
        window.dispatchEvent(new Event('auth_state_changed'));
      }
    }
    return Promise.reject(error);
  }
);

export const authService = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getProfile: () => api.get('/auth/me'),
  forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
  resetPassword: (token, new_password) => api.post('/auth/reset-password', { token, new_password }),
};

export const scannerService = {
  analyzeMessage: (content, language = 'en') => api.post('/analyze-message', { content, language }),
  analyzeUrl: (url) => api.post('/analyze-url', { url }),
  analyzeScreenshot: (formData) => api.post('/analyze-screenshot', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  verifyNews: (claim) => api.post('/verify-news', { claim }),
  downloadPdf: (data) => api.post('/generate-pdf', data, { responseType: 'blob' }),
};

export const historyService = {
  getScans: (params) => api.get('/history/scans', { params }),
  getScanDetail: (id) => api.get(`/history/scans/${id}`),
  deleteScan: (id) => api.delete(`/history/scans/${id}`),
};

export const chatbotService = {
  sendMessage: (message, language = 'en') => api.post('/chat', { message, language }),
};

export const quizService = {
  getCategories: () => api.get('/quiz/categories'),
  getQuestions: (params) => api.get('/quiz/questions', { params }),
  submitQuiz: (answers) => api.post('/quiz/submit', { answers }),
};

export const communityService = {
  createReport: (formData) => api.post('/community/reports', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  }),
  getMyReports: () => api.get('/community/reports'),
  getReportDetail: (id) => api.get(`/community/reports/${id}`),
  deleteReport: (id) => api.delete(`/community/reports/${id}`),
  getAttachmentBlob: (id) => api.get(`/community/reports/${id}/attachment`, { responseType: 'blob' }),
};

export const alertService = {
  getAlerts: (params) => api.get('/alerts', { params }),
  getAlertDetail: (id) => api.get(`/alerts/${id}`),
};

export const adminService = {
  getStats: () => api.get('/admin/stats'),
  getReports: (params) => api.get('/admin/reports', { params }),
  updateReportStatus: (id, data) => api.patch(`/admin/reports/${id}/status`, data),
  getUsers: (params) => api.get('/admin/users', { params }),
  updateUserRole: (id, is_admin) => api.patch(`/admin/users/${id}/role`, { is_admin }),
  getAuditLogs: (params) => api.get('/admin/audit-logs', { params }),
};

export default api;

