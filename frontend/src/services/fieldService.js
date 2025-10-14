import apiClient from './api';

const API_PREFIX = '/api/v1';

export default {
  /**
   * Получает все поля текущего пользователя
   */
  getFields() {
    return apiClient.get(`${API_PREFIX}/fields/`);
  },

  /**
   * Создает новое поле
   * @param {Object} fieldData - Данные поля { name: String, geometry: Object }
   */
  createField(fieldData) {
    return apiClient.post(`${API_PREFIX}/fields/`, fieldData);
  },
};