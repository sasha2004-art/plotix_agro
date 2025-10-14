import apiClient from './api';

const API_PREFIX = '/api/v1';

export default {
  getFields() {
    // ИЗМЕНЕНО: Добавлен слэш
    return apiClient.get(`${API_PREFIX}/fields/`);
  },

  createField(fieldData) {
    // ИЗМЕНЕНО: Добавлен слэш
    return apiClient.post(`${API_PREFIX}/fields/`, fieldData);
  },

  updateField(fieldId, fieldData) {
    // ИЗМЕНЕНО: Добавлен слэш
    return apiClient.put(`${API_PREFIX}/fields/${fieldId}/`, fieldData);
  },

  deleteField(fieldId) {
    // ИЗМЕНЕНО: Добавлен слэш
    return apiClient.delete(`${API_PREFIX}/fields/${fieldId}/`);
  },
};