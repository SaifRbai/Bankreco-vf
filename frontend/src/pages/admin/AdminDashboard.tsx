import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
  ResponsiveContainer, Legend,
} from 'recharts'
import { Users, Package, Star, TrendingUp, RefreshCw, AlertTriangle, CreditCard } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import KPICard from '../../components/KPICard'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'

interface StatsData {
  users: {
    total: number
    by_role: { client: number; advisor: number; admin: number }
    active_last_30d: number
    locked: number
  }
  products: {
    total: number
    active: number
    by_type: Record<string, number>
  }
  recommendations: {
    total_generated: number
    by_status: { pending: number; accepted: number; rejected: number }
    acceptance_rate: number
  }
  segments: {
    total: number
    distribution: Record<string, number>
  }
  top_recommended_products: { product_id: number; nom: string | Record<string, string>; count: number }[]
  credit_applications: {
    total: number
    pending: number
    approved: number
    rejected: number
  }
}

const TYPE_COLORS: Record<string, string> = {
  epargne: '#22c55e',
  credit: '#3b82f6',
  assurance: '#f59e0b',
  investissement: '#8b5cf6',
  retraite: '#ec4899',
}

const TYPE_LABELS: Record<string, string> = {
  epargne: 'Épargne',
  credit: 'Crédit',
  assurance: 'Assurance',
  investissement: 'Investissement',
  retraite: 'Retraite',
}

const ROLE_COLORS = ['#B45309', '#C8102E', '#D4AF37']

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-white border border-modern-gray rounded-xl shadow-lg px-3 py-2 text-xs">
      <p className="font-semibold text-amber-800 mb-1">{label}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color ?? p.fill }}>
          {p.name}: <span className="font-bold">{p.value}</span>
        </p>
      ))}
    </div>
  )
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="bg-white rounded-2xl shadow border border-modern-gray p-5">
      <h3 className="text-sm font-bold text-amber-800 mb-4">{title}</h3>
      {children}
    </div>
  )
}

function SkeletonKPI() {
  return (
    <div className="bg-white rounded-2xl p-5 shadow animate-pulse">
      <div className="h-4 bg-gray-200 rounded w-1/2 mb-3" />
      <div className="h-8 bg-gray-200 rounded w-1/3" />
    </div>
  )
}

export default function AdminDashboard() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { push } = useToastStore()
  const [stats, setStats] = useState<StatsData | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)

  async function fetchStats(isRefresh = false, silent = false) {
    if (isRefresh) setRefreshing(true)
    else if (!silent) setLoading(true)
    try {
      const res = await adminApi.getStats()
      setStats(res.data)
      setLastUpdated(new Date())
    } catch {
      // En mode silencieux (polling), on ne spamme pas de toasts d'erreur
      if (!silent) push(t('admin_dashboard.error_load'), 'error')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }

  useEffect(() => { fetchStats() }, [])

  // Temps réel : polling toutes les 30 s tant que l'auto-refresh est actif
  useEffect(() => {
    if (!autoRefresh) return
    const intervalId = setInterval(() => fetchStats(false, true), 30_000)
    return () => clearInterval(intervalId)
  }, [autoRefresh])

  const roleData = stats ? [
    { name: t('admin_dashboard.role_clients'), value: stats.users.by_role.client ?? 0 },
    { name: t('admin_dashboard.role_advisors'), value: stats.users.by_role.advisor ?? 0 },
    { name: t('admin_dashboard.role_admins'), value: stats.users.by_role.admin ?? 0 },
  ] : []

  const productTypeData = stats
    ? Object.entries(stats.products.by_type ?? {}).map(([k, v]) => ({
        name: TYPE_LABELS[k] ?? k,
        value: v,
        fill: TYPE_COLORS[k] ?? '#6b7280',
      }))
    : []

  const recoStatusData = stats
    ? [
        { name: t('admin_dashboard.reco_pending'), value: stats.recommendations.by_status.pending ?? 0, fill: '#f59e0b' },
        { name: t('admin_dashboard.reco_accepted'), value: stats.recommendations.by_status.accepted ?? 0, fill: '#22c55e' },
        { name: t('admin_dashboard.reco_rejected'), value: stats.recommendations.by_status.rejected ?? 0, fill: '#ef4444' },
      ]
    : []

  const topProducts = stats?.top_recommended_products?.slice(0, 5) ?? []

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="space-y-5 pb-10">

          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div>
              <h1 className="text-xl font-bold text-amber-800">{t('admin_dashboard.title')}</h1>
              <p className="text-sm text-gray-500">{t('admin_dashboard.subtitle')}</p>
            </div>
            <div className="flex items-center gap-2 flex-wrap">
              {lastUpdated && (
                <span className="text-xs text-gray-400">
                  {t('admin_dashboard.last_updated')} {lastUpdated.toLocaleTimeString()}
                </span>
              )}
              <button
                onClick={() => setAutoRefresh((v) => !v)}
                className={`flex items-center gap-2 px-4 py-2 border rounded-xl text-sm font-medium transition-colors ${
                  autoRefresh
                    ? 'border-emerald-300 bg-emerald-50 text-emerald-700'
                    : 'border-modern-gray bg-white text-gray-600 hover:bg-surface'
                }`}
              >
                <span className={`w-2 h-2 rounded-full ${autoRefresh ? 'bg-emerald-500 animate-pulse' : 'bg-gray-300'}`} />
                {autoRefresh ? t('admin_dashboard.live_on') : t('admin_dashboard.live_off')}
              </button>
              <button
                onClick={() => fetchStats(true)}
                disabled={refreshing}
                className="flex items-center gap-2 px-4 py-2 border border-modern-gray rounded-xl bg-white text-sm font-medium text-gray-600 hover:bg-surface transition-colors disabled:opacity-50"
              >
                <RefreshCw size={15} className={refreshing ? 'animate-spin' : ''} />
                {t('admin_dashboard.refresh')}
              </button>
            </div>
          </div>

          {/* Alert comptes verrouillés */}
          {!loading && stats && stats.users.locked > 0 && (
            <motion.div
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex items-center gap-3 bg-red-50 border border-red-200 rounded-2xl px-4 py-3"
            >
              <AlertTriangle size={18} className="text-primary flex-shrink-0" />
              <p className="text-sm text-primary font-medium flex-1">
                {stats.users.locked === 1
                  ? t('admin_dashboard.locked_alert_one', { count: stats.users.locked })
                  : t('admin_dashboard.locked_alert_other', { count: stats.users.locked })}
              </p>
              <button
                onClick={() => navigate('/admin/users')}
                className="text-xs font-bold text-primary hover:underline whitespace-nowrap"
              >
                {t('admin_dashboard.manage_users')}
              </button>
            </motion.div>
          )}

          {/* KPI Cards */}
          {loading ? (
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
              {Array.from({ length: 6 }).map((_, i) => <SkeletonKPI key={i} />)}
            </div>
          ) : stats && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4"
            >
              <KPICard title={t('admin_dashboard.kpi_users')} value={stats.users.total} icon={Users} iconColor="bg-amber-800" />
              <KPICard title={t('admin_dashboard.kpi_products')} value={stats.products.active} icon={Package} iconColor="bg-green-600" />
              <KPICard title={t('admin_dashboard.kpi_recos')} value={stats.recommendations.total_generated} icon={Star} iconColor="bg-gold" />
              <KPICard
                title={t('admin_dashboard.kpi_acceptance')}
                value={Math.round(stats.recommendations.acceptance_rate ?? 0)}
                icon={TrendingUp}
                iconColor="bg-purple-600"
                suffix="%"
              />
              <KPICard
                title={t('admin_dashboard.kpi_credit_apps')}
                value={stats.credit_applications?.total ?? 0}
                icon={CreditCard}
                iconColor="bg-blue-600"
              />
              <KPICard
                title={t('admin_dashboard.kpi_credit_pending')}
                value={stats.credit_applications?.pending ?? 0}
                icon={CreditCard}
                iconColor="bg-orange-500"
              />
            </motion.div>
          )}

          {/* Charts row 1 */}
          {!loading && stats && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="grid grid-cols-1 lg:grid-cols-2 gap-5"
            >
              <ChartCard title={t('admin_dashboard.chart_by_role')}>
                <ResponsiveContainer width="100%" height={220}>
                  <PieChart>
                    <Pie
                      data={roleData}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}`}
                      labelLine={false}
                    >
                      {roleData.map((_, i) => (
                        <Cell key={i} fill={ROLE_COLORS[i % ROLE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard title={t('admin_dashboard.chart_by_type')}>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={productTypeData} barCategoryGap="30%">
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} allowDecimals={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="value" name="Produits" radius={[6, 6, 0, 0]}>
                      {productTypeData.map((entry, i) => (
                        <Cell key={i} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>
            </motion.div>
          )}

          {/* Charts row 2 */}
          {!loading && stats && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="grid grid-cols-1 lg:grid-cols-2 gap-5"
            >
              <ChartCard title={t('admin_dashboard.chart_reco_status')}>
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={recoStatusData} barCategoryGap="35%">
                    <XAxis dataKey="name" tick={{ fontSize: 11 }}  />
                    <YAxis tick={{ fontSize: 11 }} allowDecimals={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="value" name="Recommandations" radius={[6, 6, 0, 0]}>
                      {recoStatusData.map((entry, i) => (
                        <Cell key={i} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </ChartCard>

              <ChartCard title={t('admin_dashboard.chart_segments')}>
                <div className="space-y-2 mt-1">
                  {Object.entries(stats.segments.distribution ?? {}).map(([label, count]) => {
                    const total = Object.values(stats.segments.distribution).reduce((a, b) => a + b, 0)
                    const pct = total > 0 ? Math.round((count / total) * 100) : 0
                    return (
                      <div key={label}>
                        <div className="flex items-center justify-between text-xs text-gray-600 mb-1">
                          <span className="truncate max-w-[180px]">{label}</span>
                          <span className="font-semibold text-amber-800 ml-2">{count} <span className="text-gray-400">({pct}%)</span></span>
                        </div>
                        <div className="h-1.5 bg-modern-gray rounded-full overflow-hidden">
                          <motion.div
                            className="h-full rounded-full bg-gradient-to-r from-amber-800 to-primary"
                            initial={{ width: 0 }}
                            animate={{ width: `${pct}%` }}
                            transition={{ duration: 0.8, ease: 'easeOut' }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </ChartCard>
            </motion.div>
          )}

          {/* Top produits */}
          {!loading && topProducts.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="bg-white rounded-2xl shadow border border-modern-gray overflow-hidden"
            >
              <div className="px-5 py-4 border-b border-modern-gray">
                <h3 className="text-sm font-bold text-amber-800">{t('admin_dashboard.top_products')}</h3>
              </div>
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-surface text-xs text-gray-500 uppercase tracking-wide">
                    <th className="text-left px-5 py-2.5">{t('admin_dashboard.col_rank')}</th>
                    <th className="text-left px-5 py-2.5">{t('admin_dashboard.col_product')}</th>
                    <th className="text-right px-5 py-2.5">{t('admin_dashboard.col_recos')}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-modern-gray">
                  {topProducts.map((p, i) => (
                    <tr key={p.product_id} className="hover:bg-surface transition-colors">
                      <td className="px-5 py-3">
                        <span className="w-6 h-6 rounded-full bg-amber-800 text-white text-xs font-bold flex items-center justify-center">
                          {i + 1}
                        </span>
                      </td>
                      <td className="px-5 py-3 font-medium text-elegant-black">
                        {typeof p.nom === 'string' ? p.nom : (p.nom.fr || 'N/A')}
                      </td>
                      <td className="px-5 py-3 text-right font-bold text-amber-800">{p.count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </motion.div>
          )}

        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
