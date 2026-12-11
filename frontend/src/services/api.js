import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
}

export const analysisAPI = {
  analyze: (formData) => api.post('/analysis/analyze', formData),
  history: () => api.get('/analysis/history'),
  getById: (id) => api.get(`/analysis/${id}`),
  delete: (id) => api.delete(`/analysis/${id}`),
  downloadReport: (id, type) =>
    api.get(`/analysis/${id}/download/${type}`, { responseType: 'blob' }),
}

export const adminAPI = {
  stats: () => api.get('/admin/stats'),
}

export default api
