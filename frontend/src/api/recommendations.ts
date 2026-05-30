import apiClient from './client'

export const recommendationsApi = {
  list: (statut?: string) =>
    apiClient.get('/api/recommendations/', { params: statut ? { statut } : {} }),

  detail: (id: number) => apiClient.get(`/api/recommendations/${id}/`),

  segmentMe: () => apiClient.get('/api/recommendations/segment/me/'),

  feedback: (id: number, action: 'accept' | 'reject', comment?: string) =>
    apiClient.post(`/api/recommendations/${id}/feedback/`, { action, comment }),
}
