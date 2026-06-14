import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import {
  CreditCard, CheckCircle, XCircle, Clock, Search, ChevronLeft, ChevronRight,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import KPICard from '../../components/KPICard'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'

type AppStatus = 'pending' | 'approved' | 'rejected'

interface CreditApplication {
  id: number
  offer: number
  offer_title: string
  company_name: string
  company_email: string
  sector_name: string | null
  primary_need: string | null
  requested_amount: number
  requested_duration_months: number
  message: string
  status: AppStatus
  created_at: string
}

interface Paginated {
  count: number
  next: string | null
  previous: string | null
  results: CreditApplication[]
}

const STATUS_CFG: Record<AppStatus, { label: string; color: string; bg: string; icon: typeof Clock }> = {
  pending:  { label: 'En attente', color: 'text-amber-700',  bg: 'bg-amber-500',  icon: Clock         },
  approved: { label: 'Approuvée',  color: 'text-green-700',  bg: 'bg-green-500',  icon: CheckCircle   },
  rejected: { label: 'Refusée',    color: 'text-red-700',    bg: 'bg-red-500',    icon: XCircle       },
}

const NEED_LABELS: Record<string, string> = {
  investissement: 'Investissement',
  trésorerie:     'Trésorerie',
  équipement:     'Équipement',
  immobilier:     'Immobilier',
  export:         'Export',
}

function StatusBadge({ status }: { status: AppStatus }) {
  const cfg = STATUS_CFG[status]
  const Icon = cfg.icon
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${cfg.color}`}
      style={{ backgroundColor: `${cfg.bg}18` }}
    >
      <Icon size={12} />
      {cfg.label}
    </span>
  )
}

function formatAmount(n: number) {
  return new Intl.NumberFormat('fr-TN').format(n)
}

function formatDate(iso: string) {
  return new Intl.DateTimeFormat('fr-TN', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
    timeZone: 'Africa/Tunis',
  }).format(new Date(iso))
}

export default function CreditApplicationsPage() {
  const { t } = useTranslation()
  const { push } = useToastStore()

  const [data, setData]           = useState<Paginated | null>(null)
  const [loading, setLoading]     = useState(true)
  const [page, setPage]           = useState(1)
  const [search, setSearch]       = useState('')
  const [statusFilter, setStatus] = useState<string>('')
  const [updating, setUpdating]   = useState<number | null>(null)

  const PAGE_SIZE = 20

  const fetchData = useCallback(async (p: number, s: string, st: string) => {
    setLoading(true)
    try {
      const params: Record<string, string> = { page: String(p) }
      if (s)  params.search = s
      if (st) params.status = st
      const res = await adminApi.getCreditApplications(params)
      setData(res.data as Paginated)
    } catch {
      push(t('credit_applications_page.toast_load_err'), 'error')
    } finally {
      setLoading(false)
    }
  }, [push, t])

  useEffect(() => { fetchData(page, search, statusFilter) }, [page, search, statusFilter, fetchData])

  async function updateStatus(id: number, newStatus: AppStatus) {
    setUpdating(id)
    try {
      await adminApi.updateCreditApplicationStatus(id, newStatus)
      const toastKey =
        newStatus === 'approved' ? 'toast_approved' :
        newStatus === 'rejected' ? 'toast_rejected' : 'toast_pending'
      push(t(`credit_applications_page.${toastKey}`), 'success')
      fetchData(page, search, statusFilter)
    } catch {
      push(t('credit_applications_page.toast_err'), 'error')
    } finally {
      setUpdating(null)
    }
  }

  const apps = data?.results ?? []
  const totalPages = data ? Math.ceil(data.count / PAGE_SIZE) : 1

  const pending  = apps.filter(a => a.status === 'pending').length
  const approved = apps.filter(a => a.status === 'approved').length
  const rejected = apps.filter(a => a.status === 'rejected').length

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="space-y-5 pb-10">

          {/* Header */}
          <div>
            <h1 className="text-xl font-bold text-amber-800">{t('credit_applications_page.title')}</h1>
            <p className="text-sm text-gray-500">{t('credit_applications_page.subtitle')}</p>
          </div>

          {/* KPI row */}
          {!loading && data && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="grid grid-cols-2 lg:grid-cols-4 gap-4"
            >
              <KPICard title={t('credit_applications_page.kpi_total')}    value={data.count} icon={CreditCard}   iconColor="bg-blue-600"   />
              <KPICard title={t('credit_applications_page.kpi_pending')}  value={pending}    icon={Clock}         iconColor="bg-amber-500"  />
              <KPICard title={t('credit_applications_page.kpi_approved')} value={approved}   icon={CheckCircle}   iconColor="bg-green-600"  />
              <KPICard title={t('credit_applications_page.kpi_rejected')} value={rejected}   icon={XCircle}       iconColor="bg-red-500"    />
            </motion.div>
          )}

          {/* Filters */}
          <div className="flex flex-col sm:flex-row gap-3">
            <div className="relative flex-1 max-w-sm">
              <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                type="search"
                value={search}
                onChange={e => { setSearch(e.target.value); setPage(1) }}
                placeholder={t('credit_applications_page.search_placeholder')}
                className="w-full pl-9 pr-4 py-2 text-sm border border-slate-200 rounded-xl bg-white focus:outline-none focus:border-primary focus:ring-2 focus:ring-primary/10"
              />
            </div>
            <select
              value={statusFilter}
              onChange={e => { setStatus(e.target.value); setPage(1) }}
              className="px-3 py-2 text-sm border border-slate-200 rounded-xl bg-white focus:outline-none focus:border-primary"
            >
              <option value="">{t('credit_applications_page.filter_all')}</option>
              <option value="pending">{t('credit_applications_page.filter_pending')}</option>
              <option value="approved">{t('credit_applications_page.filter_approved')}</option>
              <option value="rejected">{t('credit_applications_page.filter_rejected')}</option>
            </select>
          </div>

          {/* Count */}
          {data && (
            <p className="text-sm text-gray-500">
              {t(`credit_applications_page.count_${data.count === 1 ? 'one' : 'other'}`, { count: data.count })}
            </p>
          )}

          {/* Table */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray overflow-hidden">
            {loading ? (
              <div className="flex items-center justify-center py-20">
                <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin" />
              </div>
            ) : apps.length === 0 ? (
              <div className="py-16 text-center text-gray-400">
                <CreditCard size={36} className="mx-auto mb-3 text-gray-200" />
                <p>{search || statusFilter
                  ? t('credit_applications_page.no_results')
                  : t('credit_applications_page.no_applications')}
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-surface text-xs text-gray-500 uppercase tracking-wide border-b border-modern-gray">
                      <th className="text-left px-4 py-3">{t('credit_applications_page.col_company')}</th>
                      <th className="text-left px-4 py-3">{t('credit_applications_page.col_offer')}</th>
                      <th className="text-left px-4 py-3 hidden md:table-cell">{t('credit_applications_page.col_sector')}</th>
                      <th className="text-left px-4 py-3 hidden lg:table-cell">{t('credit_applications_page.col_need')}</th>
                      <th className="text-right px-4 py-3">{t('credit_applications_page.col_amount')}</th>
                      <th className="text-right px-4 py-3 hidden lg:table-cell">{t('credit_applications_page.col_duration')}</th>
                      <th className="text-left px-4 py-3 hidden xl:table-cell">{t('credit_applications_page.col_date')}</th>
                      <th className="text-left px-4 py-3">{t('credit_applications_page.col_status')}</th>
                      <th className="text-center px-4 py-3">{t('credit_applications_page.col_actions')}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-modern-gray">
                    {apps.map(app => (
                      <motion.tr
                        key={app.id}
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        className="hover:bg-surface/60 transition-colors"
                      >
                        {/* Company */}
                        <td className="px-4 py-3">
                          <p className="font-semibold text-elegant-black">{app.company_name}</p>
                          <p className="text-xs text-gray-400">{app.company_email}</p>
                        </td>

                        {/* Offer */}
                        <td className="px-4 py-3">
                          <span className="font-medium text-deep-blue">{app.offer_title}</span>
                        </td>

                        {/* Sector */}
                        <td className="px-4 py-3 hidden md:table-cell">
                          <span className="text-gray-600">{app.sector_name ?? '—'}</span>
                        </td>

                        {/* Need */}
                        <td className="px-4 py-3 hidden lg:table-cell">
                          <span className="text-gray-600">{app.primary_need ? (NEED_LABELS[app.primary_need] ?? app.primary_need) : '—'}</span>
                        </td>

                        {/* Amount */}
                        <td className="px-4 py-3 text-right font-semibold text-elegant-black whitespace-nowrap">
                          {formatAmount(app.requested_amount)} {t('credit_applications_page.tnd')}
                        </td>

                        {/* Duration */}
                        <td className="px-4 py-3 text-right hidden lg:table-cell text-gray-600">
                          {app.requested_duration_months} {t('credit_applications_page.months')}
                        </td>

                        {/* Date */}
                        <td className="px-4 py-3 hidden xl:table-cell text-gray-500 text-xs">
                          {formatDate(app.created_at)}
                        </td>

                        {/* Status */}
                        <td className="px-4 py-3">
                          <StatusBadge status={app.status} />
                        </td>

                        {/* Actions */}
                        <td className="px-4 py-3">
                          <div className="flex items-center justify-center gap-1.5">
                            {app.status !== 'approved' && (
                              <button
                                onClick={() => updateStatus(app.id, 'approved')}
                                disabled={updating === app.id}
                                className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-green-50 text-green-700 hover:bg-green-100 transition-colors disabled:opacity-50"
                              >
                                {t('credit_applications_page.btn_approve')}
                              </button>
                            )}
                            {app.status !== 'rejected' && (
                              <button
                                onClick={() => updateStatus(app.id, 'rejected')}
                                disabled={updating === app.id}
                                className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-red-50 text-red-700 hover:bg-red-100 transition-colors disabled:opacity-50"
                              >
                                {t('credit_applications_page.btn_reject')}
                              </button>
                            )}
                            {app.status !== 'pending' && (
                              <button
                                onClick={() => updateStatus(app.id, 'pending')}
                                disabled={updating === app.id}
                                className="px-2.5 py-1 rounded-lg text-xs font-semibold bg-amber-50 text-amber-700 hover:bg-amber-100 transition-colors disabled:opacity-50"
                              >
                                {t('credit_applications_page.btn_pending')}
                              </button>
                            )}
                          </div>
                        </td>
                      </motion.tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between text-sm text-gray-500">
              <span>{t('common.page_of', { page, total: totalPages })}</span>
              <div className="flex gap-2">
                <button
                  onClick={() => setPage(p => Math.max(1, p - 1))}
                  disabled={page === 1}
                  className="w-9 h-9 rounded-xl border border-slate-200 bg-white flex items-center justify-center hover:bg-deep-blue hover:text-white hover:border-deep-blue transition-colors disabled:opacity-40"
                >
                  <ChevronLeft size={16} />
                </button>
                <button
                  onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                  disabled={page === totalPages}
                  className="w-9 h-9 rounded-xl border border-slate-200 bg-white flex items-center justify-center hover:bg-deep-blue hover:text-white hover:border-deep-blue transition-colors disabled:opacity-40"
                >
                  <ChevronRight size={16} />
                </button>
              </div>
            </div>
          )}

        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
