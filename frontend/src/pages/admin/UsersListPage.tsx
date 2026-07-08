import { useEffect, useState, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Search, UserPlus, MoreVertical, ChevronLeft, ChevronRight, X, UserCheck, History, CheckCircle, XCircle } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import RoleBadge from '../../components/RoleBadge'
import StatusBadge from '../../components/StatusBadge'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'
import { formatDateFR, getInitials } from '../../utils/format'

interface UserItem {
  id: number
  username: string
  email: string
  role: 'client' | 'advisor' | 'admin'
  is_active: boolean
  created_at: string
  lockout_until: string | null
  client_profile?: { advisor: number | null } | null
}

interface Advisor {
  id: number
  username: string
  email: string
  matricule: string
  branch: string
  clients_count: number
}

interface PaginatedUsers {
  count: number
  next: string | null
  previous: string | null
  results: UserItem[]
}

type ActionType = 'toggle' | 'delete' | 'unlock' | null

interface LoginEntry {
  id: number
  ip_address: string | null
  user_agent: string
  timestamp: string
  success: boolean
}

function useDebounce<T>(value: T, delay = 300): T {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay)
    return () => clearTimeout(t)
  }, [value, delay])
  return debounced
}

function SkeletonRow() {
  return (
    <tr className="animate-pulse">
      {[1, 2, 3, 4, 5, 6].map((i) => (
        <td key={i} className="px-4 py-4">
          <div className="h-4 bg-gray-200 rounded w-3/4" />
        </td>
      ))}
    </tr>
  )
}

export default function UsersListPage() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const { push } = useToastStore()
  const { t } = useTranslation()

  const [data, setData] = useState<PaginatedUsers | null>(null)
  const [loading, setLoading] = useState(true)

  const [searchInput, setSearchInput] = useState(searchParams.get('search') ?? '')
  const debouncedSearch = useDebounce(searchInput)

  const roleFilter = searchParams.get('role') ?? ''
  const activeFilter = searchParams.get('is_active') ?? ''
  const page = Number(searchParams.get('page') ?? '1')

  // Dropdown state
  const [openMenu, setOpenMenu] = useState<number | null>(null)
  const menuRef = useRef<HTMLDivElement>(null)

  // Confirm dialog
  const [confirm, setConfirm] = useState<{ type: ActionType; userId: number; label: string } | null>(null)

  // Role modal
  const [roleModal, setRoleModal] = useState<{ userId: number; current: string } | null>(null)
  const [newRole, setNewRole] = useState<string>('client')

  // Assign advisor modal
  const [assignModal, setAssignModal] = useState<{ userId: number; username: string; currentAdvisorId: number | null } | null>(null)
  const [advisors, setAdvisors] = useState<Advisor[]>([])
  const [selectedAdvisor, setSelectedAdvisor] = useState<string>('')

  // Login history modal
  const [loginHistoryModal, setLoginHistoryModal] = useState<{ userId: number; username: string } | null>(null)
  const [loginHistory, setLoginHistory] = useState<LoginEntry[]>([])
  const [loginHistoryLoading, setLoginHistoryLoading] = useState(false)

  function updateParams(updates: Record<string, string>) {
    const next = new URLSearchParams(searchParams)
    Object.entries(updates).forEach(([k, v]) => {
      if (v) next.set(k, v)
      else next.delete(k)
    })
    next.set('page', '1')
    setSearchParams(next)
  }

  async function fetchUsers() {
    setLoading(true)
    try {
      const params: Record<string, string> = { page: String(page) }
      if (debouncedSearch) params.search = debouncedSearch
      if (roleFilter) params.role = roleFilter
      if (activeFilter) params.is_active = activeFilter
      const res = await adminApi.listUsers(params)
      setData(res.data)
    } catch {
      push(t('users_page.toast_load_err'), 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchUsers() }, [debouncedSearch, roleFilter, activeFilter, page])

  useEffect(() => {
    const next = new URLSearchParams(searchParams)
    if (debouncedSearch) next.set('search', debouncedSearch)
    else next.delete('search')
    next.set('page', '1')
    setSearchParams(next, { replace: true })
  }, [debouncedSearch])

  useEffect(() => {
    function handleClick(e: MouseEvent) {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setOpenMenu(null)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  async function handleToggle(userId: number) {
    try {
      console.log('Activating/Deactivating user:', userId);
      console.log('Current activeFilter:', activeFilter);
      const targetUser = data?.results.find(u => u.id === userId);
      const targetState = targetUser ? !targetUser.is_active : true;
      
      const response = await adminApi.toggleUser(userId, { is_active: targetState })
      console.log('Response from backend:', response.data);
      
      // Update local state based on the actual response from the backend
      setData(prev => prev ? {
        ...prev,
        results: prev.results.map(u => 
          u.id === userId ? { ...u, is_active: response.data.is_active } : u
        )
      } : null)
      
      push(t('users_page.toast_status_ok'), 'success')

      // If we just activated a user, and we were filtering for inactive users,
      // clear the filter to keep the user visible.
      if (response.data.is_active === true && activeFilter === 'false') {
        console.log('Clearing inactive filter...');
        const next = new URLSearchParams(searchParams)
        next.delete('is_active')
        next.set('page', '1')
        setSearchParams(next)
      }
    } catch (e) {
      console.error('Toggle failed:', e);
      fetchUsers()
      push(t('users_page.toast_status_err'), 'error')
    }
    setConfirm(null)
  }

  async function handleUnlock(userId: number) {
    try {
      await adminApi.unlockUser(userId)
      push(t('users_page.toast_unlock_ok'), 'success')
      fetchUsers()
    } catch {
      push(t('users_page.toast_unlock_err'), 'error')
    }
    setConfirm(null)
  }

  async function handleDelete(userId: number) {
    try {
      await adminApi.deleteUser(userId)
      push(t('users_page.action_delete') + ' — OK', 'success')
      fetchUsers()
    } catch {
      push(t('users_page.toast_status_err'), 'error')
    }
    setConfirm(null)
  }

  async function handleChangeRole() {
    if (!roleModal) return
    try {
      await adminApi.changeRole(roleModal.userId, { role: newRole })
      push(t('users_page.toast_role_ok'), 'success')
      fetchUsers()
    } catch {
      push(t('users_page.toast_role_err'), 'error')
    }
    setRoleModal(null)
  }

  async function openAssignModal(user: UserItem) {
    setAssignModal({
      userId: user.id,
      username: user.username,
      currentAdvisorId: user.client_profile?.advisor ?? null,
    })
    setSelectedAdvisor(user.client_profile?.advisor ? String(user.client_profile.advisor) : '')
    
    try {
      const res = await adminApi.listAdvisors()
      setAdvisors(res.data)
    } catch {
      push(t('users_page.toast_advisors_err'), 'error')
    }
  }

  async function openLoginHistory(user: UserItem) {
    setLoginHistoryModal({ userId: user.id, username: user.username })
    setLoginHistory([])
    setLoginHistoryLoading(true)
    try {
      const res = await adminApi.getUserLoginHistory(user.id)
      setLoginHistory(res.data)
    } catch {
      push(t('login_history.toast_err'), 'error')
    } finally {
      setLoginHistoryLoading(false)
    }
  }

  async function handleAssign() {
    if (!assignModal) return
    const advisorId = selectedAdvisor === '' ? null : Number(selectedAdvisor)
    try {
      await adminApi.assignAdvisor(assignModal.userId, advisorId)
      push(advisorId ? t('users_page.toast_advisor_assigned') : t('users_page.toast_advisor_removed'), 'success')
      fetchUsers()
    } catch {
      push(t('users_page.toast_advisor_err'), 'error')
    }
    setAssignModal(null)
  }

  const totalPages = data ? Math.ceil(data.count / 10) : 1

  return (
    <SidebarLayout>
      <PageTransition>

        {/* Confirm dialog */}
        <ConfirmDialog
        open={confirm !== null}
        title={
          confirm?.type === 'delete' ? t('users_page.confirm_delete_title') : 
          confirm?.type === 'unlock' ? t('users_page.confirm_unlock_title') : 
          t('users_page.confirm_status_title')
        }
        message={
          confirm?.type === 'delete'
            ? t('users_page.confirm_delete_msg', { name: confirm.label })
            : confirm?.type === 'unlock'
            ? t('users_page.confirm_unlock_msg', { name: confirm.label })
            : t('users_page.confirm_status_msg', { name: confirm?.label ?? '' })
        }
        onConfirm={() => {
          if (!confirm) return
          const { type, userId } = confirm
          setConfirm(null)
          if (type === 'toggle') handleToggle(userId)
          if (type === 'delete') handleDelete(userId)
          if (type === 'unlock') handleUnlock(userId)
        }}
        onCancel={() => setConfirm(null)}
        />

        {/* Assign advisor modal */}
        <AnimatePresence>
          {assignModal && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm"
            >
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.9, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl p-6 w-96 mx-4"
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-base font-bold text-amber-800 flex items-center gap-2">
                    <UserCheck size={18} className="text-primary" />
                    {t('users_page.assign_title')}
                  </h3>
                  <button onClick={() => setAssignModal(null)} className="text-gray-400 hover:text-gray-600">
                    <X size={18} />
                  </button>
                </div>
                <p className="text-xs text-gray-500 mb-4">
                  {t('users_page.assign_client', { name: assignModal.username })}
                </p>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">{t('users_page.advisor_label')}</label>
                <select
                  value={selectedAdvisor}
                  onChange={(e) => setSelectedAdvisor(e.target.value)}
                  className="form-input mb-5 text-sm"
                >
                  <option value="">{t('users_page.no_advisor')}</option>
                  {advisors.map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.username} · {a.branch} ({a.clients_count} clients)
                    </option>
                  ))}
                </select>
                <div className="flex gap-3">
                  <button onClick={() => setAssignModal(null)} className="flex-1 btn-outline text-sm py-2">
                    {t('common.cancel')}
                  </button>
                  <button onClick={handleAssign} className="flex-1 btn-primary text-sm py-2">
                    {t('common.confirm')}
                  </button>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Login history modal */}
        <AnimatePresence>
          {loginHistoryModal && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm"
            >
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.9, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl p-6 w-[560px] max-h-[80vh] mx-4 flex flex-col"
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-base font-bold text-deep-blue flex items-center gap-2">
                    <History size={18} className="text-deep-blue" />
                    {t('login_history.modal_title')} — {loginHistoryModal.username}
                  </h3>
                  <button onClick={() => setLoginHistoryModal(null)} className="text-gray-400 hover:text-gray-600">
                    <X size={18} />
                  </button>
                </div>
                <div className="overflow-y-auto flex-1">
                  {loginHistoryLoading ? (
                    <div className="space-y-2">
                      {[1,2,3].map(i => <div key={i} className="h-10 bg-gray-100 rounded animate-pulse" />)}
                    </div>
                  ) : loginHistory.length === 0 ? (
                    <p className="text-sm text-gray-400 text-center py-8">{t('login_history.no_history')}</p>
                  ) : (
                    <table className="w-full text-xs">
                      <thead>
                        <tr className="text-gray-500 uppercase tracking-wide border-b border-modern-gray">
                          <th className="text-left py-2 pr-3">{t('login_history.col_date')}</th>
                          <th className="text-left py-2 pr-3">{t('login_history.col_ip')}</th>
                          <th className="text-left py-2 pr-3">{t('login_history.col_status')}</th>
                          <th className="text-left py-2">{t('login_history.col_agent')}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-modern-gray">
                        {loginHistory.map((entry) => (
                          <tr key={entry.id} className="hover:bg-surface">
                            <td className="py-2 pr-3 whitespace-nowrap text-gray-500">
                              {new Intl.DateTimeFormat('fr-TN', { day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit', timeZone:'Africa/Tunis' }).format(new Date(entry.timestamp))}
                            </td>
                            <td className="py-2 pr-3 font-mono text-gray-700">{entry.ip_address ?? '—'}</td>
                            <td className="py-2 pr-3">
                              {entry.success ? (
                                <span className="flex items-center gap-1 text-green-600"><CheckCircle size={12} /> {t('login_history.success')}</span>
                              ) : (
                                <span className="flex items-center gap-1 text-primary"><XCircle size={12} /> {t('login_history.failure')}</span>
                              )}
                            </td>
                            <td className="py-2 text-gray-400 max-w-[180px] truncate" title={entry.user_agent}>{entry.user_agent || '—'}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  )}
                </div>
                <div className="pt-4">
                  <button onClick={() => setLoginHistoryModal(null)} className="w-full btn-outline text-sm py-2">
                    {t('common.cancel')}
                  </button>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Role modal */}
        <AnimatePresence>
          {roleModal && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm"
            >
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.9, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl p-6 w-80 mx-4"
              >
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-base font-bold text-amber-800">{t('users_page.change_role_title')}</h3>
                  <button onClick={() => setRoleModal(null)} className="text-gray-400 hover:text-gray-600">
                    <X size={18} />
                  </button>
                </div>
                <select
                  value={newRole}
                  onChange={(e) => setNewRole(e.target.value)}
                  className="form-input mb-5"
                >
                  <option value="client">{t('roles.client')}</option>
                  <option value="advisor">{t('roles.advisor')}</option>
                  <option value="admin">{t('roles.admin')}</option>
                </select>
                <div className="flex gap-3">
                  <button onClick={() => setRoleModal(null)} className="flex-1 btn-outline text-sm py-2">
                    {t('common.cancel')}
                  </button>
                  <button onClick={handleChangeRole} className="flex-1 btn-primary text-sm py-2">
                    {t('common.confirm')}
                  </button>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="space-y-4 pb-10">
          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div>
              <h1 className="text-xl font-bold text-amber-800">{t('users_page.title')}</h1>
              {!loading && data && (
                <p className="text-sm text-gray-500">{t('users_page.count_one', { count: data.count })}</p>
              )}
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => navigate('/admin/users/create')}
                className="flex items-center gap-2 btn-primary px-4 py-2 text-sm"
              >
                <UserPlus size={16} /> {t('users_page.btn_new')}
              </button>
            </div>
          </div>

          {/* Filters */}
          <div className="flex flex-wrap gap-3 bg-white rounded-2xl border border-modern-gray shadow p-4">
            <div className="relative flex-1 min-w-48">
              <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder={t('users_page.search_placeholder')}
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
                className="form-input pl-9 text-sm"
              />
            </div>
            <select
              value={roleFilter}
              onChange={(e) => updateParams({ role: e.target.value })}
              className="form-input text-sm w-44"
            >
              <option value="">{t('roles.all')}</option>
              <option value="client">{t('roles.client')}</option>
              <option value="advisor">{t('roles.advisor')}</option>
              <option value="admin">{t('roles.admin')}</option>
            </select>
            <select
              value={activeFilter}
              onChange={(e) => updateParams({ is_active: e.target.value })}
              className="form-input text-sm w-36"
            >
              <option value="">{t('status.all')}</option>
              <option value="true">{t('status.active')}</option>
              <option value="false">{t('status.inactive')}</option>
            </select>
          </div>

          {/* Table */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray overflow-hidden" ref={menuRef}>
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-surface border-b border-modern-gray text-xs font-semibold text-gray-500 uppercase tracking-wide">
                  <th className="text-left px-4 py-3">{t('users_page.col_user')}</th>
                  <th className="text-left px-4 py-3 hidden md:table-cell">{t('users_page.col_email')}</th>
                  <th className="text-left px-4 py-3">{t('users_page.col_role')}</th>
                  <th className="text-left px-4 py-3">{t('users_page.col_status')}</th>
                  <th className="text-left px-4 py-3 hidden lg:table-cell">{t('users_page.col_created')}</th>
                  <th className="text-right px-4 py-3">{t('users_page.col_actions')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-modern-gray">
                {loading ? (
                  Array.from({ length: 8 }).map((_, i) => <SkeletonRow key={i} />)
                ) : !data?.results.length ? (
                  <tr>
                    <td colSpan={6} className="py-16 text-center text-gray-400 text-sm">
                      {t('users_page.no_users')}
                    </td>
                  </tr>
                ) : (
                  data.results.map((user) => (
                    <motion.tr
                      key={user.id}
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="hover:bg-surface transition-colors relative"
                    >
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2.5">
                          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-800 to-primary flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                            {getInitials(user.username)}
                          </div>
                          <span className="font-medium text-elegant-black">{user.username}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-gray-500 hidden md:table-cell">{user.email}</td>
                      <td className="px-4 py-3">
                        <RoleBadge role={user.role} />
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge status={user.is_active ? 'active' : 'inactive'} />
                      </td>
                      <td className="px-4 py-3 text-gray-500 hidden lg:table-cell">
                        {formatDateFR(user.created_at)}
                      </td>
                      <td className="px-4 py-3 text-right">
                        <div className="relative inline-block">
                          <button
                            onClick={() => setOpenMenu(openMenu === user.id ? null : user.id)}
                            className="p-1.5 rounded-lg hover:bg-surface text-gray-500 hover:text-amber-800 transition-colors"
                          >
                            <MoreVertical size={16} />
                          </button>
                          <AnimatePresence>
                            {openMenu === user.id && (
                              <motion.div
                                initial={{ opacity: 0, scale: 0.95, y: -4 }}
                                animate={{ opacity: 1, scale: 1, y: 0 }}
                                exit={{ opacity: 0, scale: 0.95, y: -4 }}
                                className="absolute right-0 top-8 z-20 bg-white rounded-xl shadow-xl border border-modern-gray w-44 py-1 text-sm"
                              >
                                <button
                                  onClick={() => {
                                    openLoginHistory(user)
                                    setOpenMenu(null)
                                  }}
                                  className="w-full text-left px-4 py-2 hover:bg-surface text-gray-700 transition-colors flex items-center gap-2"
                                >
                                  <History size={14} className="text-deep-blue" />
                                  {t('login_history.action_view')}
                                </button>
                                <button
                                  onClick={() => {
                                    setNewRole(user.role)
                                    setRoleModal({ userId: user.id, current: user.role })
                                    setOpenMenu(null)
                                  }}
                                  className="w-full text-left px-4 py-2 hover:bg-surface text-gray-700 transition-colors"
                                >
                                  {t('users_page.action_change_role')}
                                </button>
                                {user.role === 'client' && (
                                  <button
                                    onClick={() => {
                                      openAssignModal(user)
                                      setOpenMenu(null)
                                    }}
                                    className="w-full text-left px-4 py-2 hover:bg-surface text-gray-700 transition-colors flex items-center gap-2"
                                  >
                                    <UserCheck size={14} className="text-amber-800" />
                                    {t('users_page.action_assign_advisor')}
                                  </button>
                                )}
                                {user.lockout_until && (
                                  <button
                                    onClick={() => {
                                      setConfirm({ type: 'unlock', userId: user.id, label: user.username })
                                      setOpenMenu(null)
                                    }}
                                    className="w-full text-left px-4 py-2 hover:bg-surface text-green-600 transition-colors font-medium"
                                  >
                                    {t('users_page.action_unlock')}
                                  </button>
                                )}
                                <button
                                  onClick={() => {
                                    setConfirm({ type: 'toggle', userId: user.id, label: user.username })
                                    setOpenMenu(null)
                                  }}
                                  className="w-full text-left px-4 py-2 hover:bg-surface text-gray-700 transition-colors"
                                >
                                  {user.is_active ? t('users_page.action_deactivate') : t('users_page.action_activate')}
                                </button>
                                <div className="border-t border-modern-gray my-1" />
                                <button
                                  onClick={() => {
                                    setConfirm({ type: 'delete', userId: user.id, label: user.username })
                                    setOpenMenu(null)
                                  }}
                                  className="w-full text-left px-4 py-2 hover:bg-red-50 text-primary transition-colors"
                                >
                                  {t('users_page.action_delete')}
                                </button>
                              </motion.div>
                            )}
                          </AnimatePresence>
                        </div>
                      </td>
                    </motion.tr>
                  ))
                )}
              </tbody>
            </table>

            {/* Pagination */}
            {!loading && data && data.count > 10 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-modern-gray bg-surface">
                <p className="text-xs text-gray-500">
                  {t('common.page_of', { page, total: totalPages })}
                </p>
                <div className="flex gap-2">
                  <button
                    disabled={!data.previous}
                    onClick={() => {
                      const next = new URLSearchParams(searchParams)
                      next.set('page', String(page - 1))
                      setSearchParams(next)
                    }}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    <ChevronLeft size={14} /> {t('common.previous')}
                  </button>
                  <button
                    disabled={!data.next}
                    onClick={() => {
                      const next = new URLSearchParams(searchParams)
                      next.set('page', String(page + 1))
                      setSearchParams(next)
                    }}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                  >
                    {t('common.next')} <ChevronRight size={14} />
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
