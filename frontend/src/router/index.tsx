import { createBrowserRouter, Navigate } from 'react-router-dom'
import ProtectedRoute from './ProtectedRoute'
import { useAuthStore } from '../store/authStore'

// Auth pages
import LoginPage from '../pages/auth/LoginPage'
import ChangePasswordPage from '../pages/auth/ChangePasswordPage'

// Client pages
import ClientDashboard from '../pages/client/ClientDashboard'
import QuestionnairePage from '../pages/client/QuestionnairePage'
import ProfilePage from '../pages/client/ProfilePage'
import ProductDetailPage from '../pages/client/ProductDetailPage'

// Advisor pages
import AdvisorPortfolio from '../pages/advisor/AdvisorPortfolio'
import AdvisorClientDetail from '../pages/advisor/AdvisorClientDetail'

// Admin pages
import AdminDashboard from '../pages/admin/AdminDashboard'
import UsersListPage from '../pages/admin/UsersListPage'
import CreateUserPage from '../pages/admin/CreateUserPage'
import ProductsPage from '../pages/admin/ProductsPage'
import AuditLogsPage from '../pages/admin/AuditLogsPage'

// Guard for /change-password — requires auth but no role check
function ChangePasswordRoute() {
  const { user, accessToken } = useAuthStore()
  if (!accessToken || !user) return <Navigate to="/login" replace />
  return <ChangePasswordPage />
}

// Redirect root by role
function RootRedirect() {
  const user = useAuthStore((s) => s.user)
  if (!user) return <Navigate to="/login" replace />
  if (user.role === 'admin') return <Navigate to="/admin/dashboard" replace />
  if (user.role === 'advisor') return <Navigate to="/advisor/portfolio" replace />
  return <Navigate to="/client/dashboard" replace />
}

// 403 page
function ForbiddenPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-surface">
      <div className="text-center">
        <div className="text-8xl font-black text-primary mb-4">403</div>
        <p className="text-deep-blue text-xl font-semibold">Accès refusé</p>
        <p className="text-gray-500 mt-2">Vous n'avez pas la permission d'accéder à cette page.</p>
        <a href="/login" className="mt-6 inline-block btn-primary">Retour à la connexion</a>
      </div>
    </div>
  )
}

// 404 page
function NotFoundPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-surface">
      <div className="text-center">
        <div className="text-8xl font-black text-deep-blue mb-4">404</div>
        <p className="text-deep-blue text-xl font-semibold">Page introuvable</p>
        <p className="text-gray-500 mt-2">La page que vous cherchez n'existe pas.</p>
        <a href="/" className="mt-6 inline-block btn-primary">Retour à l'accueil</a>
      </div>
    </div>
  )
}

export const router = createBrowserRouter([
  { path: '/', element: <RootRedirect /> },
  { path: '/login', element: <LoginPage /> },
  { path: '/change-password', element: <ChangePasswordRoute /> },
  { path: '/403', element: <ForbiddenPage /> },

  {
    path: '/client/dashboard',
    element: <ProtectedRoute allowedRoles={['client']}><ClientDashboard /></ProtectedRoute>,
  },
  {
    path: '/client/questionnaire',
    element: <ProtectedRoute allowedRoles={['client']}><QuestionnairePage /></ProtectedRoute>,
  },
  {
    path: '/client/profile',
    element: <ProtectedRoute allowedRoles={['client']}><ProfilePage /></ProtectedRoute>,
  },
  {
    path: '/client/products/:id',
    element: <ProtectedRoute allowedRoles={['client']}><ProductDetailPage /></ProtectedRoute>,
  },

  {
    path: '/advisor/portfolio',
    element: <ProtectedRoute allowedRoles={['advisor']}><AdvisorPortfolio /></ProtectedRoute>,
  },
  {
    path: '/advisor/clients/:id',
    element: <ProtectedRoute allowedRoles={['advisor']}><AdvisorClientDetail /></ProtectedRoute>,
  },

  {
    path: '/admin/dashboard',
    element: <ProtectedRoute allowedRoles={['admin']}><AdminDashboard /></ProtectedRoute>,
  },
  {
    path: '/admin/users',
    element: <ProtectedRoute allowedRoles={['admin']}><UsersListPage /></ProtectedRoute>,
  },
  {
    path: '/admin/users/create',
    element: <ProtectedRoute allowedRoles={['admin']}><CreateUserPage /></ProtectedRoute>,
  },
  {
    path: '/admin/products',
    element: <ProtectedRoute allowedRoles={['admin']}><ProductsPage /></ProtectedRoute>,
  },
  {
    path: '/admin/audit-logs',
    element: <ProtectedRoute allowedRoles={['admin']}><AuditLogsPage /></ProtectedRoute>,
  },

  { path: '*', element: <NotFoundPage /> },
])
