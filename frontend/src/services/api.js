import axios from 'axios';

const apiClient = axios.create({
  // УБЕДИТЕСЬ, ЧТО ЗДЕСЬ НЕТ /api/v1
  // В продакшене baseURL пустой -> запросы идут на тот же origin (/api/v1/...)
  // и nginx проксирует их на backend. В dev-режиме работает Vite proxy (vite.config.js).
  baseURL: import.meta.env.VITE_API_BASE_URL ?? '',
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

export default apiClient;