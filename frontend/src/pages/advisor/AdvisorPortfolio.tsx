import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Search, Users, ChevronRight, Briefcase,
  CheckCircle, Star, PieChart as PieIcon, AlertTriangle,
} from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import StatusBadge from '../../components/StatusBadge'
import KPICard from '../../components/KPICard'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'
import {
  translateSituationPro,
  formatDT,
  getInitials,
} from '../../utils/format'

interface ClientSummary {
  id: number
  user: { username: string; email: string; is_active: boolean }
  date_naissance: string | null
  situation_familiale: string
  situation_pro: string
  revenus_net: string
  nb_enfants: number
  segment_label?: string
  nb_recommandations_total?: number
  nb_recommandations_accepted?: number
  nb_recommandations_rejected?: number
  acceptance_rate?: number | null
  completion_pct?: number
}

function AcceptanceBadge({ rate }: { rate?: number | null }) {
  const { t } = useTranslation()
  if (rate === null || rate === undefined) {
    return <span className="text-xs text-gray-400 italic">{t('advisor_portfolio.no_feedback')}</span>
  }
  let tone = 'bg-amber-100 text-amber-700'
  if (rate >= 70) tone = 'bg-emerald-100 text-emerald-700'
  else if (rate < 30) tone = 'bg-red-100 text-primary'
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold ${tone}`}>
      {rate}%
    </span>
  )
}

interface PortfolioStats {
  advisor: { matricule: string; branch: string }
  total_clients: number
  active_clients: number
  segments_distribution: Record<string, number>
  risk_distribution: Record<string, number>
  recommendations: {
    total_generated: number
    pending: number
    accepted: number
    rejected: number
    acceptance_rate: number
  }
}

const STATUS_COLORS: Record<string, string> = {
  accepted: '#10b981',
  rejected: '#C8102E',
  pending: '#D4AF37',
}
const SEGMENT_COLOR = '#B45309'

function StatsTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-modern-gray rounded-xl shadow-lg px-3 py-2 text-xs">
      {label && <p className="font-semibold text-amber-800 mb-1">{label}</p>}
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color ?? p.fill }}>
          {p.name}: <span className="font-bold">{p.value}</span>
        </p>
      ))}
    </div>
  )
}

function ChartCard({ title, icon: Icon, children }: { title: string; icon: typeof Users; children: React.ReactNode }) {
  return (
    <div className="bg-white rounded-2xl shadow border border-modern-gray p-5">
      <div className="flex items-center gap-2 mb-3">
        <Icon size={14} className="text-amber-800" />
        <h3 className="text-sm font-bold text-amber-800">{title}</h3>
      </div>
      {children}
    </div>
  )
}

function SkeletonKPI() {
  return (
    <div className="bg-white rounded-2xl p-5 shadow animate-pulse">
      <div className="h-3 bg-gray-200 rounded w-1/2 mb-3" />
      <div className="h-8 bg-gray-200 rounded w-1/3" />
    </div>
  )
}

const stagger = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06 } },
}
const fadeUp = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0 },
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

function SkeletonCard() {
  return (
    <div className="bg-white rounded-2xl p-4 shadow animate-pulse space-y-3">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gray-200 flex-shrink-0" />
        <div className="space-y-1.5 flex-1">
          <div className="h-4 bg-gray-200 rounded w-2/3" />
          <div className="h-3 bg-gray-100 rounded w-1/2" />
        </div>
      </div>
      <div className="h-3 bg-gray-100 rounded w-full" />
    </div>
  )
}

export default function AdvisorPortfolio() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t } = useTranslation()

  const [clients, setClients] = useState<ClientSummary[]>([])
  const [stats, setStats] = useState<PortfolioStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [statsLoading, setStatsLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')

  async function fetchPortfolio() {
    setLoading(true)
    setError('')
    try {
      const res = await adminApi.advisorPortfolio()
      const data: ClientSummary[] = res.data.results ?? res.data
      setClients(data)
    } catch {
      setError(t('advisor_portfolio.error_load'))
      push(t('common.error_generic'), 'error')
    } finally {
      setLoading(false)
    }
  }

  async function fetchStats() {
    setStatsLoading(true)
    try {
      const res = await adminApi.advisorPortfolioStats()
      setStats(res.data)
    } catch {
      // Silencieux : la liste reste utilisable même si les KPIs échouent
    } finally {
      setStatsLoading(false)
    }
  }

  useEffect(() => {
    fetchPortfolio()
    fetchStats()
  }, [])

  const recoStatusData = useMemo(() => {
    if (!stats) return []
    const r = stats.recommendations
    return [
      { name: t('advisor_portfolio.status_accepted'), value: r.accepted, color: STATUS_COLORS.accepted },
      { name: t('advisor_portfolio.status_rejected'), value: r.rejected, color: STATUS_COLORS.rejected },
      { name: t('advisor_portfolio.status_pending'), value: r.pending, color: STATUS_COLORS.pending },
    ].filter((d) => d.value > 0)
  }, [stats, t])

  const segmentsData = useMemo(() => {
    if (!stats) return []
    return Object.entries(stats.segments_distribution).map(([name, value]) => ({
      name, value,
    }))
  }, [stats])

  const filtered = useMemo(() => {
    const q = search.toLowerCase().trim()
    if (!q) return clients
    return clients.filter(
      (c) =>
        c.user.username.toLowerCase().includes(q) ||
        c.user.email.toLowerCase().includes(q)
    )
  }, [clients, search])

  const incompleteCount = useMemo(
    () => clients.filter((c) => (c.completion_pct ?? 100) < 80).length,
    [clients]
  )

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="space-y-5 pb-10">
          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-800 to-primary flex items-center justify-center">
                <Briefcase size={20} className="text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-amber-800">{t('advisor_portfolio.title')}</h1>
                {!loading && (
                  <p className="text-sm text-gray-500">
                    {t('advisor_portfolio.clients_one', { count: clients.length })}
                  </p>
                )}
              </div>
            </div>

            {/* Search */}
            <div className="relative">
              <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder={t('advisor_portfolio.search_placeholder')}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9 pr-4 py-2 text-sm border border-modern-gray rounded-xl bg-white focus:outline-none focus:ring-2 focus:ring-primary/30 focus:border-primary transition-all w-60"
              />
            </div>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-2xl p-4 text-center">
              <p className="text-primary text-sm font-medium mb-2">{error}</p>
              <button onClick={fetchPortfolio} className="btn-primary px-4 py-1.5 text-sm">{t('common.retry')}</button>
            </div>
          )}

          {/* ----------------------------------------------------------------
              KPI section — portfolio overview
             ---------------------------------------------------------------- */}
          <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
            {statsLoading || !stats ? (
              Array.from({ length: 5 }).map((_, i) => <SkeletonKPI key={i} />)
            ) : (
              <>
                <KPICard
                  title={t('advisor_portfolio.kpi_assigned')}
                  value={stats.total_clients}
                  icon={Users}
                  accent="blue"
                />
                <KPICard
                  title={t('advisor_portfolio.kpi_active')}
                  value={stats.active_clients}
                  icon={CheckCircle}
                  accent="green"
                />
                <KPICard
                  title={t('advisor_portfolio.kpi_recos')}
                  value={stats.recommendations.total_generated}
                  icon={Star}
                  accent="gold"
                />
                <KPICard
                  title={t('advisor_portfolio.kpi_acceptance')}
                  value={stats.recommendations.acceptance_rate}
                  suffix=" %"
                  icon={Briefcase}
                  accent="red"
                />
                <KPICard
                  title={t('advisor_portfolio.kpi_incomplete')}
                  value={incompleteCount}
                  icon={AlertTriangle}
                  accent="red"
                />
              </>
            )}
          </div>

          {/* ----------------------------------------------------------------
              Charts — segment distribution + reco status
             ---------------------------------------------------------------- */}
          {!statsLoading && stats && (segmentsData.length > 0 || recoStatusData.length > 0) && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Segments bar chart */}
              {segmentsData.length > 0 && (
                <ChartCard title={t('advisor_portfolio.chart_segments')} icon={Users}>
                  <ResponsiveContainer width="100%" height={220}>
                    <BarChart data={segmentsData} margin={{ top: 8, right: 12, left: -16, bottom: 0 }}>
                      <XAxis
                        dataKey="name"
                        tick={{ fontSize: 11, fill: '#64748b' }}
                        interval={0}
                        angle={-15}
                        textAnchor="end"
                        height={50}
                      />
                      <YAxis tick={{ fontSize: 11, fill: '#64748b' }} allowDecimals={false} />
                      <Tooltip content={<StatsTooltip />} />
                      <Bar dataKey="value" name={t('advisor_portfolio.col_client')} fill={SEGMENT_COLOR} radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </ChartCard>
              )}

              {/* Reco status pie chart */}
              {recoStatusData.length > 0 && (
                <ChartCard title={t('advisor_portfolio.chart_reco_status')} icon={PieIcon}>
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie
                        data={recoStatusData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={45}
                        outerRadius={75}
                        paddingAngle={3}
                      >
                        {recoStatusData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip content={<StatsTooltip />} />
                      <Legend
                        verticalAlign="bottom"
                        height={28}
                        iconType="circle"
                        wrapperStyle={{ fontSize: 11 }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                </ChartCard>
              )}
            </div>
          )}

          {/* Desktop table */}
          <div className="hidden md:block bg-white rounded-2xl shadow border border-modern-gray overflow-hidden">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-surface border-b border-modern-gray text-xs font-semibold text-gray-500 uppercase tracking-wide">
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_client')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_segment')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_status')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_income')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_recos')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_acceptance')}</th>
                  <th className="text-left px-4 py-3">{t('advisor_portfolio.col_actions')}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-modern-gray">
                {loading ? (
                  Array.from({ length: 5 }).map((_, i) => <SkeletonRow key={i} />)
                ) : filtered.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="py-16 text-center">
                      <Users size={40} className="text-modern-gray mx-auto mb-3" />
                      <p className="text-gray-400 text-sm">
                        {search ? t('advisor_portfolio.no_results') : t('advisor_portfolio.no_clients')}
                      </p>
                    </td>
                  </tr>
                ) : (
                  filtered.map((client) => (
                    <motion.tr
                      key={client.id}
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      className="hover:bg-surface transition-colors group"
                    >
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-800 to-primary flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                            {getInitials(client.user.username)}
                          </div>
                          <div className="min-w-0">
                            <div className="flex items-center gap-1.5">
                              <p className="font-medium text-elegant-black truncate">{client.user.username}</p>
                              {(client.completion_pct ?? 100) < 80 && (
                                <span title={`Profil incomplet (${client.completion_pct ?? 0}%)`}>
                                  <AlertTriangle size={13} className="text-amber-500 flex-shrink-0" />
                                </span>
                              )}
                            </div>
                            <p className="text-xs text-gray-400 truncate">{client.user.email}</p>
                          </div>
                        </div>
                      </td>
                      <td className="px-4 py-3">
                        {client.segment_label && client.segment_label !== 'Non segmenté' ? (
                          <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium bg-amber-800/10 text-amber-800">
                            {client.segment_label}
                          </span>
                        ) : (
                          <span className="text-xs text-gray-400 italic">{t('advisor_portfolio.not_segmented')}</span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge status={client.user.is_active ? 'active' : 'inactive'} />
                      </td>
                      <td className="px-4 py-3 text-gray-600 text-sm">
                        {client.revenus_net ? formatDT(parseFloat(client.revenus_net)) : '—'}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600">
                        <span className="font-semibold text-amber-800">{client.nb_recommandations_total ?? 0}</span>
                        {(client.nb_recommandations_accepted ?? 0) > 0 && (
                          <span className="text-xs text-emerald-600 ml-1">
                            ({client.nb_recommandations_accepted}✓)
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3">
                        <AcceptanceBadge rate={client.acceptance_rate} />
                      </td>
                      <td className="px-4 py-3">
                        <button
                          onClick={() => navigate(`/advisor/clients/${client.id}`)}
                          className="flex items-center gap-1 text-xs font-semibold text-amber-800 hover:text-primary transition-colors"
                        >
                          {t('advisor_portfolio.btn_see_file')} <ChevronRight size={14} />
                        </button>
                      </td>
                    </motion.tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {/* Mobile cards */}
          <div className="md:hidden space-y-3">
            {loading ? (
              Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)
            ) : filtered.length === 0 ? (
              <div className="bg-white rounded-2xl p-10 text-center shadow">
                <Users size={36} className="text-modern-gray mx-auto mb-3" />
                <p className="text-gray-400 text-sm">
                  {search ? t('advisor_portfolio.no_results') : t('advisor_portfolio.no_clients')}
                </p>
              </div>
            ) : (
              <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-3">
                {filtered.map((client) => (
                  <motion.div
                    key={client.id}
                    variants={fadeUp}
                    onClick={() => navigate(`/advisor/clients/${client.id}`)}
                    className="bg-white rounded-2xl p-4 shadow border border-modern-gray cursor-pointer hover:shadow-lg transition-shadow"
                  >
                    <div className="flex items-center justify-between gap-3">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-800 to-primary flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
                          {getInitials(client.user.username)}
                        </div>
                        <div>
                          <div className="flex items-center gap-1.5">
                            <p className="font-semibold text-amber-800 text-sm">{client.user.username}</p>
                            {(client.completion_pct ?? 100) < 80 && (
                              <AlertTriangle size={13} className="text-amber-500 flex-shrink-0" />
                            )}
                          </div>
                          <p className="text-xs text-gray-400">{client.user.email}</p>
                        </div>
                      </div>
                      <StatusBadge status={client.user.is_active ? 'active' : 'inactive'} />
                    </div>
                    <div className="mt-3 pt-3 border-t border-modern-gray space-y-2 text-xs">
                      <div className="flex items-center justify-between text-gray-500">
                        <span>{client.situation_pro ? translateSituationPro(client.situation_pro) : '—'}</span>
                        <span className="font-medium text-gray-700">
                          {client.revenus_net ? formatDT(parseFloat(client.revenus_net)) : '—'}
                        </span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-gray-500">
                          {client.nb_recommandations_total ?? 0} reco · {client.nb_recommandations_accepted ?? 0}✓
                        </span>
                        <AcceptanceBadge rate={client.acceptance_rate} />
                      </div>
                    </div>
                  </motion.div>
                ))}
              </motion.div>
            )}
          </div>
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
