import apiClient from './api';

const API_PREFIX = '/api/v1';

export default {
  /**
   * @param {number} fieldId ID поля.
   * @param {number} searchDays Глубина поиска в днях.
   */
  startFastAnalysis(fieldId, searchDays) {
    return apiClient.post(`${API_PREFIX}/analysis/fast/${fieldId}`, null, {
      params: {
        search_days: searchDays,
      },
    });
  },

  /**
   * Запрашивает запуск детального анализа для указанного поля.
   * @param {number} fieldId ID поля.
   * @returns {Promise} Promise от axios запроса.
   */
  startDetailedAnalysis(fieldId, analysisDate) {
    const config = {};
    if (analysisDate) {
      config.params = { analysis_date: analysisDate };
    }
    return apiClient.post(`${API_PREFIX}/analysis/detailed/${fieldId}`, null, config);
  },

  analyzePhoto(file, crop, note) {
    const formData = new FormData();
    formData.append('file', file);
    if (crop) formData.append('crop', crop);
    if (note) formData.append('note', note);
    return apiClient.post(`${API_PREFIX}/analysis/photo`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};