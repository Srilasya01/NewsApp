import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// News API
export const newsAPI = {
  getNews: (params) => api.get('/api/news/', { params }),
  getNewsById: (id) => api.get(`/api/news/${id}`),
  getLatestNews: (params) => api.get('/api/news/latest/list', { params }),
  searchNews: (params) => api.get('/api/news/search/results', { params }),
  getNewsByCategory: (category, params) => api.get(`/api/news/category/${category}`, { params }),
  refreshNews: () => api.post('/api/news/refresh'),
  getLastUpdated: () => api.get('/api/news/status/last-updated'),
};

export default api;
