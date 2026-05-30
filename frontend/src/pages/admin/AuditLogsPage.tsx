import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ChevronLeft, ChevronRight, Shield } from 'lucide-react'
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

const ACTION_CONFIG: Record<string, { label: string; color: string; bg: string }> = {
  create_user:    { label: 'Créer utilisateur',  color: 'text-green-700',  bg: 'bg-green-500'  },
  delete_user:    { label: 'Supprimer',           color: 'text-red-700',    bg: 'bg-red-500'    },
  toggle_active:  { label: 'Toggle statut',       color: 'text-amber-700',  bg: 'bg-amber-500'  },
  change_role:    { label: 'Changer rôle',        color: 'text-blue-700',   bg: 'bg-blue-500'   },
  create_product: { label: 'Créer produit',       color: 'text-green-700',  bg: 'bg-green-500'  },
  update_product: { label: 'Modifier produit',    color: 'text-purple-700', bg: 'bg-purple-500' },
  delete_product: { label: 'Supprimer produit',   color: 'text-red-700',    bg: 'bg-red-500'    },
}

const ACTION_OPTIONS = [
  { value: '',               label: 'Toutes les actions' },
  { value: 'create_user',    label: 'Créer utilisateur'  },
  { value: 'delete_user',    label: 'Supprimer utilisateur' },
  { value: 'toggle_active',  label: 'Toggle statut'      },
  { value: 'change_role',    label: 'Changer rôle'       },
  { value: 'create_product', label: 'Créer produit'      },
  { value: 'update_product', label: 'Modifier produit'   },
  { value: 'delete_product', label: 'Supprimer produit'  },
]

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
  const cfg = ACTION_CONFIG[action]
  if (!cfg) return <span className="text-xs font-medium text-gray-500">{action}</span>
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-opacity-10 ${cfg.color}`}
      style={{ backgroundColor: `${cfg.bg}18` }}>
      {cfg.label}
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

export default function AuditLogsPage() {
  const { push } = useToastStore()
  const [searchParams, setSearchParams] = useSearchParams()
  const actionFilter = searchParams.get('action') ?? ''
  const page = Number(searchParams.get('page') ?? '1')

  const [data, setData] = useState<PaginatedLogs | null>(null)
  const [loading, setLoading] = useState(true)

  async function fetchLogs() {
    setLoading(true)
    try {
      const params: Record<string, string> = { page: String(page) }
      if (actionFilter) params.action = actionFilter
      const res = await adminApi.getAuditLogs(params)
      setData(res.data)
    } catch {
      push('Impossible de charger les journaux', 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchLogs() }, [actionFilter, page])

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
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-deep-blue to-primary flex items-center justify-center">
                <Shield size={20} className="text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-deep-blue">Journal d'Audit</h1>
                {!loading && data && (
                  <p className="text-sm text-gray-500">{data.count} entrée{data.count !== 1 ? 's' : ''} au total</p>
                )}
              </div>
            </div>

            <select
              value={actionFilter}
              onChange={(e) => {
                const next = new URLSearchParams(searchParams)
                if (e.target.value) next.set('action', e.target.value)
                else next.delete('action')
                next.set('page', '1')
                setSearchParams(next)
              }}
              className="form-input text-sm w-52"
            >
              {ACTION_OPTIONS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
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
                <p className="text-gray-400 text-sm">Aucune entrée dans le journal.</p>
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
                          {log.target_user && (
                            <>
                              <span className="text-gray-400">→</span>
                              <span className="text-deep-blue font-medium">{log.target_user}</span>
                            </>
                          )}
                        </div>
                        {log.detail && (
                          <p className="text-xs text-gray-500 mt-0.5 break-words whitespace-pre-wrap" title={log.detail}>{log.detail}</p>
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
                Page <span className="font-semibold text-deep-blue">{page}</span> sur{' '}
                <span className="font-semibold text-deep-blue">{totalPages}</span>
              </p>
              <div className="flex gap-2">
                <button
                  disabled={!data.previous}
                  onClick={() => goPage(page - 1)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <ChevronLeft size={14} /> Précédent
                </button>
                <button
                  disabled={!data.next}
                  onClick={() => goPage(page + 1)}
                  className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-modern-gray bg-white text-xs font-medium text-gray-600 hover:bg-surface disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  Suivant <ChevronRight size={14} />
                </button>
              </div>
            </div>
          )}

        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
