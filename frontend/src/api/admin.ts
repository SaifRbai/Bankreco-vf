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
  toggleUser: (id: number) => apiClient.post(`/api/admin/users/${id}/toggle/`),
  deleteUser: (id: number) => apiClient.delete(`/api/admin/users/${id}/delete/`),
  changeRole: (id: number, data: Record<string, unknown>) =>
    apiClient.post(`/api/admin/users/${id}/change-role/`, data),

  listAdvisors: () => apiClient.get('/api/admin/advisors/'),
  assignAdvisor: (userId: number, advisorId: number | null) =>
    apiClient.post(`/api/admin/users/${userId}/assign-advisor/`, { advisor_id: advisorId }),

  getAuditLogs: (params?: Record<string, string>) =>
    apiClient.get('/api/admin/audit-logs/', { params }),

  advisorPortfolio: () => apiClient.get('/api/advisor/portfolio/'),
  advisorPortfolioStats: () => apiClient.get('/api/advisor/stats/'),
  advisorClientDetail: (id: number) => apiClient.get(`/api/advisor/clients/${id}/`),
}
