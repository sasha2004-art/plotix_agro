// frontend/src/services/userService.js

import apiClient from './api';

const API_PREFIX = '/api/v1';

export default {
  getMe() {
    return apiClient.get(`${API_PREFIX}/users/me`);
  },
};