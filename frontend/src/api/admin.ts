import apiClient from './client'

export const adminApi = {
  getStats: () => apiClient.get('/api/admin/statistics/'),

  listUsers: (params?: Record<string, string>) =>
    apiClient.get('/api/admin/users/', { params }),
  createUser: (data: Record<string, unknown>) =>
    apiClient.post('/api/admin/users/create/', data),
  getUser: (id: number) => apiClient.get(`/api/admin/users/${id}/`),
  updateUser: (id: number, data: Record<string, unknown>) =>
    apiClient.patch(`/api/admin/users/${id}/update/`, data),
  toggleUser: (id: number, data?: { is_active: boolean }) => apiClient.post(`/api/admin/users/${id}/toggle/`, data),
  unlockUser: (id: number) => apiClient.post(`/api/admin/users/${id}/unlock/`),
  deleteUser: (id: number) => apiClient.delete(`/api/admin/users/${id}/delete/`),
  changeRole: (id: number, data: Record<string, unknown>) =>
    apiClient.post(`/api/admin/users/${id}/change-role/`, data),

  listAdvisors: () => apiClient.get('/api/admin/advisors/'),
  assignAdvisor: (userId: number, advisorId: number | null) =>
    apiClient.post(`/api/admin/users/${userId}/assign-advisor/`, { advisor_id: advisorId }),

  getAuditLogs: (params?: Record<string, string>) =>
    apiClient.get('/api/admin/audit-logs/', { params }),
  clearAuditLogs: () =>
    apiClient.delete('/api/admin/audit-logs/'),

  getCreditApplications: (params?: Record<string, string>) =>
    apiClient.get('/api/admin/credit-applications/', { params }),
  updateCreditApplicationStatus: (id: number, status: 'pending' | 'approved' | 'rejected') =>
    apiClient.patch(`/api/admin/credit-applications/${id}/`, { status }),

  listCreditOffers: () => apiClient.get('/api/admin/credit-offers/'),
  createCreditOffer: (data: Record<string, unknown>) =>
    apiClient.post('/api/admin/credit-offers/', data),
  updateCreditOffer: (id: number, data: Record<string, unknown>) =>
    apiClient.patch(`/api/admin/credit-offers/${id}/`, data),
  deleteCreditOffer: (id: number) =>
    apiClient.delete(`/api/admin/credit-offers/${id}/`),

  listSectors: () => apiClient.get('/api/admin/sectors/'),
  createSector: (data: Record<string, unknown>) =>
    apiClient.post('/api/admin/sectors/', data),
  updateSector: (id: number, data: Record<string, unknown>) =>
    apiClient.patch(`/api/admin/sectors/${id}/`, data),
  deleteSector: (id: number) =>
    apiClient.delete(`/api/admin/sectors/${id}/`),

  getUserLoginHistory: (id: number) =>
    apiClient.get(`/api/admin/users/${id}/login-history/`),

  advisorPortfolio: () => apiClient.get('/api/advisor/portfolio/'),
  advisorPortfolioStats: () => apiClient.get('/api/advisor/stats/'),
  advisorClientDetail: (id: number) => apiClient.get(`/api/advisor/clients/${id}/`),

  getClientNotes: (clientId: number) =>
    apiClient.get(`/api/advisor/clients/${clientId}/notes/`),
  addClientNote: (clientId: number, content: string) =>
    apiClient.post(`/api/advisor/clients/${clientId}/notes/`, { content }),
  deleteClientNote: (clientId: number, noteId: number) =>
    apiClient.delete(`/api/advisor/clients/${clientId}/notes/${noteId}/`),

  pushManualRecommendation: (clientId: number, productId: number, justification: string) =>
    apiClient.post(`/api/advisor/clients/${clientId}/recommend/`, { product_id: productId, justification }),

  getClientSegmentHistory: (clientId: number) =>
    apiClient.get(`/api/advisor/clients/${clientId}/segment-history/`),

  listActiveProducts: () => apiClient.get('/api/products/?is_active=true'),
}
