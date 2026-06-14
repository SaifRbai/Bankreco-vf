import { createBrowserRouter, Navigate } from 'react-router-dom'
import ProtectedRoute from './ProtectedRoute'
import { useAuthStore } from '../store/authStore'
import { isTokenExpired } from '../utils/jwt'

// Auth pages
import LoginPage from '../pages/auth/LoginPage'
import ChangePasswordPage from '../pages/auth/ChangePasswordPage'
import RegisterPage from '../pages/auth/RegisterPage'

// Client pages
import ClientDashboard from '../pages/client/ClientDashboard'
import QuestionnairePage from '../pages/client/QuestionnairePage'
import CompanyQuestionnairePage from '../pages/client/CompanyQuestionnairePage'
import ProfilePage from '../pages/client/ProfilePage'
import ProductDetailPage from '../pages/client/ProductDetailPage'
import CreditOffersPage from '../pages/client/CreditOffersPage'

// Advisor pages
import AdvisorPortfolio from '../pages/advisor/AdvisorPortfolio'
import AdvisorClientDetail from '../pages/advisor/AdvisorClientDetail'

// Admin pages
import AdminDashboard from '../pages/admin/AdminDashboard'
import UsersListPage from '../pages/admin/UsersListPage'
import CreateUserPage from '../pages/admin/CreateUserPage'
import ProductsPage from '../pages/admin/ProductsPage'
import AuditLogsPage from '../pages/admin/AuditLogsPage'
import CreditApplicationsPage from '../pages/admin/CreditApplicationsPage'
import CreditOffersAdminPage from '../pages/admin/CreditOffersAdminPage'

// Guard for /change-password — requires auth but no role check
function ChangePasswordRoute() {
  const { user, accessToken, logout } = useAuthStore()
  if (!accessToken || !user || isTokenExpired(accessToken)) {
    if (accessToken) logout()
    return <Navigate to="/login" replace />
  }
  return <ChangePasswordPage />
}

// Redirect root by role
function RootRedirect() {
  const user = useAuthStore((s) => s.user)
  if (!user) return <Navigate to="/login" replace />
  if (user.role === 'admin') return <Navigate to="/admin/dashboard" replace />
  if (user.role === 'advisor') return <Navigate to="/advisor/portfolio" replace />
  if (user.role === 'client' || user.role === 'client_societe') return <Navigate to="/client/dashboard" replace />
  return <Navigate to="/login" replace />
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
  { path: '/register', element: <RegisterPage /> },
  { path: '/change-password', element: <ChangePasswordRoute /> },
  { path: '/403', element: <ForbiddenPage /> },

  {
    path: '/client/dashboard',
    element: <ProtectedRoute allowedRoles={['client', 'client_societe']}><ClientDashboard /></ProtectedRoute>,
  },
  {
    path: '/client/questionnaire',
    element: <ProtectedRoute allowedRoles={['client']}><QuestionnairePage /></ProtectedRoute>,
  },
  {
    path: '/client/company-questionnaire',
    element: <ProtectedRoute allowedRoles={['client_societe']}><CompanyQuestionnairePage /></ProtectedRoute>,
  },
  {
    path: '/client/profile',
    element: <ProtectedRoute allowedRoles={['client', 'client_societe']}><ProfilePage /></ProtectedRoute>,
  },
  {
    path: '/client/products/:id',
    element: <ProtectedRoute allowedRoles={['client', 'client_societe']}><ProductDetailPage /></ProtectedRoute>,
  },
  {
    path: '/client/credit-offers',
    element: <ProtectedRoute allowedRoles={['client', 'client_societe']}><CreditOffersPage /></ProtectedRoute>,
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
    path: '/admin/credit-applications',
    element: <ProtectedRoute allowedRoles={['admin']}><CreditApplicationsPage /></ProtectedRoute>,
  },
  {
    path: '/admin/credit-offers',
    element: <ProtectedRoute allowedRoles={['admin']}><CreditOffersAdminPage /></ProtectedRoute>,
  },
  {
    path: '/admin/audit-logs',
    element: <ProtectedRoute allowedRoles={['admin']}><AuditLogsPage /></ProtectedRoute>,
  },

  { path: '*', element: <NotFoundPage /> },
])
