import apiClient from './api';

export default {
  /**
   * Получает все поля текущего пользователя
   */
  getFields() {
    return apiClient.get('/api/v1/fields/');
  },

  /**
   * Создает новое поле
   * @param {Object} fieldData - Данные поля { name: String, geometry: Object }
   */
  createField(fieldData) {
    return apiClient.post('/api/v1/fields/', fieldData);
  },
};