import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { decodeToken } from '../utils/jwt'
import type { JwtPayload } from '../utils/jwt'

interface AuthUser {
  id: number
  username: string
  role: 'client' | 'client_societe' | 'advisor' | 'admin'
  must_change_password: boolean
}

interface AuthState {
  user: AuthUser | null
  accessToken: string | null
  refreshToken: string | null
  login: (accessToken: string, refreshToken: string) => void
  logout: () => void
  updateTokens: (access: string, refresh: string) => void
  setMustChangePassword: (value: boolean) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,

      login: (accessToken, refreshToken) => {
        const payload: JwtPayload | null = decodeToken(accessToken)
        if (!payload) return
        set({
          accessToken,
          refreshToken,
          user: {
            id: payload.user_id,
            username: payload.username,
            role: payload.role,
            must_change_password: payload.must_change_password ?? false,
          },
        })
      },

      logout: () => {
        set({ user: null, accessToken: null, refreshToken: null })
      },

      updateTokens: (access, refresh) => {
        const payload = decodeToken(access)
        if (!payload) return
        set((state) => ({
          accessToken: access,
          refreshToken: refresh,
          user: state.user
            ? { ...state.user, id: payload.user_id, username: payload.username,
                role: payload.role, must_change_password: payload.must_change_password ?? false }
            : null,
        }))
      },

      setMustChangePassword: (value) => {
        set((state) => ({
          user: state.user ? { ...state.user, must_change_password: value } : null,
        }))
      },
    }),
    { name: 'bankreco_auth' }
  )
)
