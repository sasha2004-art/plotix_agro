import apiClient from './api';

export default {
  register(userData) {
    return apiClient.post('/auth/register', userData);
  },
  
  login(credentials) {
    // Для FastAPI OAuth2PasswordRequestForm требуется Content-Type x-www-form-urlencoded
    const formData = new URLSearchParams();
    formData.append('username', credentials.email);
    formData.append('password', credentials.password);

    return apiClient.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
  },

  logout() {
    localStorage.removeItem('access_token');
    // Можно также удалить заголовок из экземпляра axios, если это необходимо
    delete apiClient.defaults.headers.common['Authorization'];
  },
};