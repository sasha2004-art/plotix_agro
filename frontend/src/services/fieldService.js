import apiClient from './api';

const API_PREFIX = '/api/v1'; // Определяем префикс здесь

export default {
  getFields() {
    // Добавляем префикс к каждому вызову
    return apiClient.get(`${API_PREFIX}/fields/`);
  },

  createField(fieldData) {
    // Добавляем префикс к каждому вызову
    return apiClient.post(`${API_PREFIX}/fields/`, fieldData);
  },
};