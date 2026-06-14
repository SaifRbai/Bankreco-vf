import { Navigate, useLocation } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { isTokenExpired } from '../utils/jwt'

interface Props {
  allowedRoles: ('client' | 'client_societe' | 'advisor' | 'admin')[]
  children: React.ReactNode
}

export default function ProtectedRoute({ allowedRoles, children }: Props) {
  const { user, accessToken, logout } = useAuthStore()
  const location = useLocation()

  if (!accessToken || !user || isTokenExpired(accessToken)) {
    if (accessToken) logout()
    return <Navigate to="/login" state={{ from: location }} replace />
  }

  if (user.must_change_password && location.pathname !== '/change-password') {
    return <Navigate to="/change-password" replace />
  }

  if (!allowedRoles.includes(user.role)) {
    return <Navigate to="/403" replace />
  }

  return <>{children}</>
}
