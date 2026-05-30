import apiClient from './client'

export const productsApi = {
  list: (params?: Record<string, string>) => apiClient.get('/api/products/', { params }),
  detail: (id: number) => apiClient.get(`/api/products/${id}/`),
  create: (data: Record<string, unknown>) => apiClient.post('/api/products/create/', data),
  update: (id: number, data: Record<string, unknown>) =>
    apiClient.patch(`/api/products/${id}/update/`, data),
  delete: (id: number) => apiClient.delete(`/api/products/${id}/delete/`),
}
