import apiClient from './client'
import axios from 'axios'

export const authApi = {
  login: (email: string, password: string) =>
    axios.post('http://localhost:8000/api/auth/token/', { email, password }),

  changePassword: (old_password: string, new_password: string, confirm_password: string) =>
    apiClient.post('/api/auth/change-password/', { old_password, new_password, confirm_password }),

  forgotPassword: (email: string) =>
    axios.post('http://localhost:8000/api/auth/forgot-password/', { email }),

  register: (data: Record<string, unknown>) =>
    axios.post('http://localhost:8000/api/auth/register/', data),
}
