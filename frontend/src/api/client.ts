import axios from 'axios'
import { useAuthStore } from '../store/authStore'
import i18n from '../i18n'

const apiClient = axios.create({
  baseURL: 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token and language header to every request
apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  // Add Language header
  config.headers['Accept-Language'] = i18n.language
  return config
})

// Refresh token on 401
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      const { refreshToken, updateTokens, logout } = useAuthStore.getState()
      if (!refreshToken) {
        logout()
        window.location.href = '/login'
        return Promise.reject(error)
      }
      try {
        const res = await axios.post('http://localhost:8000/api/auth/token/refresh/', {
          refresh: refreshToken,
        })
        const { access, refresh } = res.data
        updateTokens(access, refresh)
        original.headers.Authorization = `Bearer ${access}`
        return apiClient(original)
      } catch {
        logout()
        window.location.href = '/login'
        return Promise.reject(error)
      }
    }
    return Promise.reject(error)
  }
)

export default apiClient
