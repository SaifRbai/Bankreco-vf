import apiClient from './client'

export const profileApi = {
  getMe: () => apiClient.get('/api/profile/me/'),
  updateMe: (data: Record<string, unknown>) => apiClient.put('/api/profile/me/', data),
  submitQuestionnaire: (data: Record<string, unknown>) =>
    apiClient.post('/api/profile/questionnaire/', data),
}
