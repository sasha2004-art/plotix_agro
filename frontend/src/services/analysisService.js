import apiClient from './api';

const API_PREFIX = '/api/v1';

export default {
  /**
   * Запрашивает запуск быстрого анализа для указанного поля.
   * @param {number} fieldId ID поля.
   * @returns {Promise} Promise от axios запроса.
   */
  startFastAnalysis(fieldId) {
    return apiClient.post(`${API_PREFIX}/analysis/fast/${fieldId}`);
  },

  /**
   * Запрашивает запуск детального анализа для указанного поля.
   * @param {number} fieldId ID поля.
   * @returns {Promise} Promise от axios запроса.
   */
  startDetailedAnalysis(fieldId) {
    return apiClient.post(`${API_PREFIX}/analysis/detailed/${fieldId}`);
  },
};