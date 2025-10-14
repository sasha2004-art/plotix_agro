import apiClient from './api';

const API_PREFIX = '/api/v1'; // Определяем префикс здесь

export default {
  register(userData) {
    // Добавляем префикс к каждому вызову
    return apiClient.post(`${API_PREFIX}/auth/register`, userData);
  },
  
  login(credentials) {
    const formData = new URLSearchParams();
    formData.append('username', credentials.email);
    formData.append('password', credentials.password);

    return apiClient.post(`${API_PREFIX}/auth/login`, formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
  },

  logout() {
    localStorage.removeItem('access_token');
    delete apiClient.defaults.headers.common['Authorization'];
  },
};