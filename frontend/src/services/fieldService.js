import apiClient from './api';

const API_PREFIX = '/api/v1'; // ПРЕФИКС ДОБАВЛЯЕТСЯ ЗДЕСЬ

export default {
  getFields() {
    return apiClient.get(`${API_PREFIX}/fields`);
  },

  createField(fieldData) {
    return apiClient.post(`${API_PREFIX}/fields`, fieldData);
  },

  updateField(fieldId, fieldData) {
    return apiClient.put(`${API_PREFIX}/fields/${fieldId}`, fieldData);
  },

  deleteField(fieldId) {
    return apiClient.delete(`${API_PREFIX}/fields/${fieldId}`);
  },
};