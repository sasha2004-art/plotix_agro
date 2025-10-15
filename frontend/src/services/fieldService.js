import apiClient from './api';

const API_PREFIX = '/api/v1'; // ПРЕФИКС ДОБАВЛЯЕТСЯ ЗДЕСЬ

export default {
  getFields() {
    return apiClient.get(`${API_PREFIX}/fields/`);
  },

  createField(fieldData) {
    return apiClient.post(`${API_PREFIX}/fields/`, fieldData);
  },
  getAnalysisHistory(fieldId) {
    return apiClient.get(`${API_PREFIX}/fields/${fieldId}/analyses`);
  },
};
