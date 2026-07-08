import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ChevronLeft, ChevronRight, Shield, Search, X, Trash2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'

interface AuditLog {
  id: number
  admin: string
  action: string
  target_user: string | null
  detail: string
  timestamp: string
}

interface PaginatedLogs {
  count: number
  next: string | null
  previous: string | null
  results: AuditLog[]
}

const ACTION_CONFIG: Record<string, { color: string; bg: string }> = {
  create_user:    { color: 'text-green-700',  bg: 'bg-green-500'  },
  delete_user:    { color: 'text-red-700',    bg: 'bg-red-500'    },
  toggle_active:  { color: 'text-amber-700',  bg: 'bg-amber-500'  },
  change_role:    { color: 'text-blue-700',   bg: 'bg-blue-500'   },
  create_product: { color: 'text-green-700',  bg: 'bg-green-500'  },
  update_product: { color: 'text-purple-700', bg: 'bg-purple-500' },
  delete_product: { color: 'text-red-700',    bg: 'bg-red-500'    },
}

function formatTunis(iso: string): string {
  return new Intl.DateTimeFormat('fr-TN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'Africa/Tunis',
  }).format(new Date(iso))
}

function ActionBadge({ action }: { action: string }) {
  const { t } = useTranslation()
  const cfg = ACTION_CONFIG[action]

  const ACTION_LABELS: Record<string, string> = {
    create_user:    t('audit_page.action_create_user'),
    delete_user:    t('audit_page.action_delete_user'),
    toggle_active:  t('audit_page.action_toggle'),
    change_role:    t('audit_page.action_change_role'),
    create_product: t('audit_page.action_create_product'),
    update_product: t('audit_page.action_update_product'),
    delete_product: t('audit_page.action_delete_product'),
  }

  const label = ACTION_LABELS[action]
  if (!cfg || !label) return <span className="text-xs font-medium text-gray-500">{action}</span>
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-opacity-10 ${cfg.color}`}
      style={{ backgroundColor: `${cfg.bg}18` }}>
      {label}
    </span>
  )
}

function TimelineDot({ action }: { action: string }) {
  const cfg = ACTION_CONFIG[action]
  return (
    <div className={`w-3 h-3 rounded-full flex-shrink-0 ${cfg?.bg ?? 'bg-gray-400'} ring-2 ring-white shadow`} />
  )
}

function SkeletonEntry() {
  return (
    <div className="flex gap-4 animate-pulse">
      <div className="flex flex-col items-center">
        <div className="w-3 h-3 rounded-full bg-gray-200 ring-2 ring-white flex-shrink-0" />
        <div className="w-0.5 flex-1 bg-gray-100 mt-1" />
      </div>
      <div className="pb-6 flex-1 space-y-2">
        <div className="h-3 bg-gray-200 rounded w-1/4" />
        <div className="h-4 bg-gray-100 rounded w-1/2" />
        <div className="h-3 bg-gray-100 rounded w-3/4" />
      </div>
    </div>
  )
}

function extractDictValue(raw: string): string {
  // Extract the 'fr' value (or first available) from a Python-style dict string like {'fr': 'Plan Retraite', 'en': '', 'ar': ''}
  const frMatch = raw.match(/'fr'\s*:\s*'([^']*)'/)
  if (frMatch && frMatch[1]) return frMatch[1]
  // fallback: first non-empty value
  const anyMatch = raw.match(/'[^']+'\s*:\s*'([^']+)'/)
  return anyMatch ? anyMatch[1] : raw
}

function formatDetail(detail: string): string {
  // Replace every occurrence of a Python dict-style string with a human-readable value
  // Handles: {'fr': 'X'}, {'fr': 'X', 'en': 'Y', 'ar': 'Z'}, etc.
  return detail.replace(/\{(?:'[^']*'\s*:\s*'[^']*'(?:\s*,\s*)?)+\}/g, (match) => {
    return extractDictValue(match)
  })
}

export default function AuditLogsPage() {
  const { t } = useTranslation()
  const { push } = useToastStore()
  const [searchParams, setSearchParams] = useSearchParams()
  const actionFilter  = searchParams.get('action')    ?? ''
  const dateFrom      = searchParams.get('date_from') ?? ''
  const dateTo        = searchParams.get('date_to')   ?? ''
  const adminFilter   = searchParams.get('admin')     ?? ''
  const page = Number(searchParams.get('page') ?? '1')

  const [data, setData] = useState<PaginatedLogs | null>(null)
  const [loading, setLoading] = useState(true)

  const ACTION_OPTIONS = [
    { value: '',               label: t('audit_page.filter_all') },
    { value: 'create_user',    label: t('audit_page.action_create_user') },
    { value: 'delete_user',    label: t('audit_page.action_delete_user') },
    { value: 'toggle_active',  label: t('audit_page.action_toggle') },
    { value: 'change_role',    label: t('audit_page.action_change_role') },
    { value: 'create_product', label: t('audit_page.action_create_product') },
    { value: 'update_product', label: t('audit_page.action_update_product') },
    { value: 'delete_product', label: t('audit_page.action_delete_product') },
  ]

  async function fetchLogs() {
    setLoading(true)
    try {
      const params: Record<string, string> = { page: String(page) }
      if (actionFilter) params.action = actionFilter
      if (dateFrom)     params.date_from = dateFrom
      if (dateTo)       params.date_to   = dateTo
      if (adminFilter)  params.admin     = adminFilter
      const res = await adminApi.getAuditLogs(params)
      setData(res.data)
    } catch {
      push(t('audit_page.toast_load_err'), 'error')
    } finally {
      setLoading(false)
    }
  }

  async function handleClearHistory() {
    if (!confirm("Voulez-vous vraiment supprimer tout l'historique d'audit ? Cette action est irréversible.")) return
    setLoading(true)
    try {
      await adminApi.clearAuditLogs()
      push("Historique supprimé avec succès", 'success')
      fetchLogs()
    } catch {
      push("Erreur lors de la suppression de l'historique", 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchLogs() }, [actionFilter, dateFrom, dateTo, adminFilter, page])

  function setFilter(key: string, value: string) {
    const next = new URLSearchParams(searchParams)
    if (value) next.set(key, value)
    else next.delete(key)
    next.set('page', '1')
    setSearchParams(next)
  }

  function clearFilters() {
    setSearchParams(new URLSearchParams())
  }

  const hasActiveFilters = actionFilter || dateFrom || dateTo || adminFilter

  const totalPages = data ? Math.ceil(data.count / 20) : 1

  function goPage(n: number) {
    const next = new URLSearchParams(searchParams)
    next.set('page', String(n))
    setSearchParams(next)
  }

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="max-w-3xl mx-auto space-y-5 pb-10">

          {/* Header */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-deep-blue to-primary flex items-center justify-center flex-shrink-0">
              <Shield size={20} className="text-white" />
            </div>
            <div className="flex-1">
              <h1 className="text-xl font-bold text-deep-blue">{t('audit_page.title')}</h1>
              {!loading && data && (
                <p className="text-sm text-gray-500">
                  {data.count === 1
                    ? t('audit_page.count_one', { count: data.count })
                    : t('audit_page.count_other', { count: data.count })}
                </p>
              )}
            </div>
            <button
              onClick={handleClearHistory}
              disabled={loading || !data?.results.length}
              className="flex items-center gap-2 px-4 py-2 bg-red-50 text-red-600 font-semibold text-sm rounded-xl hover:bg-red-100 disabled:opacity-50 transition-colors"
            >
              <Trash2 size={16} /> Supprimer l'historique
            </button>
          </div>

          {/* Filter bar */}
          <div className="bg-white rounded-2xl border border-modern-gray shadow p-4 flex flex-wrap gap-3 items-end">
            <div className="flex-1 min-w-40">
              <label className="block text-xs font-medium text-gray-500 mb-1">{t('audit_page.filter_action')}</label>
              <select
                value={actionFilter}
                onChange={(e) => setFilter('action', e.target.value)}
                className="form-input text-sm"
              >
                {ACTION_OPTIONS.map((o) => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </div>
            <div className="min-w-36">
              <label className="block text-xs font-medium text-gray-500 mb-1">{t('audit_page.filter_date_from')}</label>
              <input
                type="date"
                value={dateFrom}
                onChange={(e) => setFilter('date_from', e.target.value)}
                className="form-input text-sm"
              />
            </div>
            <div className="min-w-36">
              <label className="block text-xs font-medium text-gray-500 mb-1">{t('audit_page.filter_date_to')}</label>
              <input
                type="date"
                value={dateTo}
                onChange={(e) => setFilter('date_to', e.target.value)}
                className="form-input text-sm"
              />
            </div>
            <div className="flex-1 min-w-40">
              <label className="block text-xs font-medium text-gray-500 mb-1">{t('audit_page.filter_admin')}</label>
              <div className="relative">
                <Search size={13} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  value={adminFilter}
                  onChange={(e) => setFilter('admin', e.target.value)}
                  placeholder={t('audit_page.filter_admin_ph')}
                  className="form-input text-sm pl-8"
                />
              </div>
            </div>
            {hasActiveFilters && (
              <button
                onClick={clearFilters}
                className="flex items-center gap-1.5 px-3 py-2 rounded-xl border border-modern-gray bg-white text-xs font-medium text-gray-500 hover:bg-red-50 hover:text-primary transition-colors self-end"
              >
                <X size={13} /> {t('common.clear_filters')}
              </button>
            )}
          </div>

          {/* Timeline */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
            {loading ? (
              <div className="space-y-0">
                {Array.from({ length: 8 }).map((_, i) => <SkeletonEntry key={i} />)}
              </div>
            ) : !data?.results.length ? (
              <div className="py-12 text-center">
                <Shield size={36} className="text-modern-gray mx-auto mb-3" />
                <p className="text-gray-400 text-sm">{t('audit_page.no_entries')}</p>
              </div>
            ) : (
              <div className="relative">
                {/* Vertical line */}
                <div className="absolute left-[5px] top-3 bottom-0 w-0.5 bg-modern-gray" />

                <div className="space-y-0">
                  {data.results.map((log, idx) => (
                    <motion.div
                      key={log.id}
                      initial={{ opacity: 0, x: -8 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: idx * 0.04 }}
                      className="flex gap-4"
                    >
                      {/* Dot + line */}
                      <div className="flex flex-col items-center z-10 pt-0.5">
                        <TimelineDot action={log.action} />
                        {idx < data.results.length - 1 && (
                          <div className="w-0.5 flex-1 bg-modern-gray mt-1" />
                        )}
                      </div>

                      {/* Content */}
                      <div className="pb-6 flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap mb-1">
                          <ActionBadge action={log.action} />
                          <span className="text-xs text-gray-400">{formatTunis(log.timestamp)}</span>
                        </div>
                        <div className="flex items-center gap-1.5 text-sm">
                          <span className="font-semibold text-elegant-black">{log.admin}</span>
                          {log.target_user && log.target_user !== '-' && log.target_user !== 'N/A' && (
                            <>
                              <span className="text-gray-400">→</span>
                              <span className="text-deep-blue font-medium">{log.target_user}</span>
                            </>
                          )}
                        </div>
                        {log.detail && (
                          <p className="text-xs text-gray-500 mt-0.5 break-words whitespace-pre-wrap" title={log.detail}>
                            {formatDetail(log.detail)}
                          </p>
                        )}
                      </div>
                    </motion.div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Pagination */}
          {!loading && data && data.count > 20 && (
            <div className="flex items-center justify-between px-1">
              <p className="text-xs text-gray-500">
                {t('common.page_of', { page, total: totalPages })}
              </p>
              <div className="flex gap-2">
                <button
                  disabled={!data.previous}
                  onClick={() => goPage(page - 1)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <ChevronLeft size={14} /> {t('common.previous')}
                </button>
                <button
                  disabled={!data.next}
                  onClick={() => goPage(page + 1)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  {t('common.next')} <ChevronRight size={14} />
                </button>
              </div>
            </div>
          )}

        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
