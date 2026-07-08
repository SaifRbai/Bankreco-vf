import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  User, Star, CheckCircle, XCircle, ClipboardList, Package, TrendingUp,
  Wallet, Target, ArrowRight, Sparkles, ShieldCheck,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ScoreBar from '../../components/ScoreBar'
import StatusBadge from '../../components/StatusBadge'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { profileApi } from '../../api/profile'
import { recommendationsApi } from '../../api/recommendations'
import { formatDT, translateToleranceRisque, translateProductType } from '../../utils/format'
import { useAuthStore } from '../../store/authStore'
import { useLocalized } from '../../hooks/useLocalized'

interface ProfileData {
  capacite_epargne: number
  charges_mensuelles: number
  tolerance_risque: 'low' | 'medium' | 'high'
  produits_detenus: string[]
  projets: string[]
  priorites: string[]
  segment: number | null
  segment_label: string | null
  completion_pct: number
  missing_fields: string[]
}

const MISSING_FIELDS_MAP: Record<string, string> = {
  capacite_epargne: 'Capacité d\'épargne',
  charges_mensuelles: 'Charges mensuelles',
  tolerance_risque: 'Tolérance au risque',
  produits_detenus: 'Produits détenus',
  projets: 'Projets',
  priorites: 'Priorités',
}

interface RecommendationData {
  id: number
  product: { id: number; nom: string | Record<string, string>; type: string; taux_interet: string; description: string | Record<string, string> }
  score_relevance: number
  justification: string
  statut: 'pending' | 'accepted' | 'rejected'
  date_generation: string
}

const stagger = { hidden: {}, show: { transition: { staggerChildren: 0.08 } } }
const fadeUp = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { duration: 0.5, ease: [0.22, 1, 0.36, 1] } },
}

function SkeletonCard() {
  return (
    <div className="bg-white rounded-2xl p-5 border border-slate-100 shadow-soft-lift">
      <div className="skeleton h-3 w-1/3 mb-3" />
      <div className="skeleton h-8 w-1/2 mb-2" />
      <div className="skeleton h-2.5 w-full" />
    </div>
  )
}

function RiskPill({ risk }: { risk: string }) {
  const tones: Record<string, string> = {
    low:    'bg-emerald-50 text-emerald-700 ring-emerald-200',
    medium: 'bg-amber-50 text-amber-700 ring-amber-200',
    high:   'bg-primary-50 text-primary-700 ring-primary-200',
  }
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-tight ring-1 ${tones[risk] ?? 'bg-slate-100 text-slate-600 ring-slate-200'}`}>
      <Target size={11} strokeWidth={2.5} />
      {translateToleranceRisque(risk)}
    </span>
  )
}

export default function ClientDashboard() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { user } = useAuthStore()
  const { t } = useTranslation()
  const { getLocalized } = useLocalized()
  const questionnairePath = user?.role === 'client_societe' ? '/client/company-questionnaire' : '/client/questionnaire'

  const [profile, setProfile] = useState<ProfileData | null>(null)
  const [recommendations, setRecommendations] = useState<RecommendationData[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState<number | null>(null)

  async function fetchData() {
    setLoading(true)
    setError('')
    try {
      const [profRes, recoRes] = await Promise.all([
        profileApi.getMe(),
        recommendationsApi.list(),
      ])
      setProfile(profRes.data)
      const all: RecommendationData[] = recoRes.data.results ?? recoRes.data
      setRecommendations(all.slice(0, 3))
    } catch {
      setError(t('client_dashboard.error_load'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  const [confirmReject, setConfirmReject] = useState<number | null>(null)

  async function handleFeedback(id: number, action: 'accept' | 'reject') {
    if (submitting !== null) return
    setSubmitting(id)
    try {
      await recommendationsApi.feedback(id, action)
      setRecommendations((prev) =>
        prev.map((r) => r.id === id ? { ...r, statut: action === 'accept' ? 'accepted' : 'rejected' } : r)
      )
      push(action === 'accept' ? t('client_dashboard.toast_accepted') : t('client_dashboard.toast_rejected'), action === 'accept' ? 'success' : 'info')
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status
      if (status === 409) {
        // Already processed — sync local state
        setRecommendations((prev) =>
          prev.map((r) => r.id === id ? { ...r, statut: action === 'accept' ? 'accepted' : 'rejected' } : r)
        )
        push(t('client_dashboard.toast_already_processed', 'Cette recommandation a déjà été traitée.'), 'info')
      } else {
        push(t('client_dashboard.toast_error'), 'error')
      }
    } finally {
      setSubmitting(null)
    }
  }

  const greeting = (() => {
    const h = new Date().getHours()
    if (h < 12) return t('client_dashboard.greeting_morning')
    if (h < 18) return t('client_dashboard.greeting_afternoon')
    return t('client_dashboard.greeting_evening')
  })()

  const acceptedCount = recommendations.filter((r) => r.statut === 'accepted').length

  return (
    <SidebarLayout>
      <PageTransition>
        <ConfirmDialog
          open={confirmReject !== null}
          title={t('client_dashboard.confirm_reject_title')}
          message={t('client_dashboard.confirm_reject_msg')}
          onConfirm={() => { if (confirmReject !== null) { handleFeedback(confirmReject, 'reject'); setConfirmReject(null) } }}
          onCancel={() => setConfirmReject(null)}
        />

        <motion.div variants={stagger} initial="hidden" animate="show" className="space-y-6 pb-10">

          {/* ═══════════════════════════════ HERO */}
          <motion.section
            variants={fadeUp}
            className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-amber-900 via-amber-800 to-stone-900 text-white shadow-premium"
          >
            {/* Decorative grid */}
            <div
              className="absolute inset-0 opacity-[0.06]"
              style={{
                backgroundImage:
                  'linear-gradient(rgba(255,255,255,1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,1) 1px, transparent 1px)',
                backgroundSize: '40px 40px',
              }}
            />

            {/* Blobs */}
            <motion.div
              animate={{ scale: [1, 1.1, 1], rotate: [0, 6, 0] }}
              transition={{ duration: 14, repeat: Infinity, ease: 'easeInOut' }}
              className="absolute -top-24 -right-12 w-80 h-80 rounded-full opacity-25"
              style={{ background: 'radial-gradient(circle, #C8102E 0%, transparent 65%)' }}
            />
            <motion.div
              animate={{ scale: [1.1, 1, 1.1] }}
              transition={{ duration: 12, repeat: Infinity, ease: 'easeInOut' }}
              className="absolute -bottom-24 left-1/3 w-72 h-72 rounded-full opacity-20"
              style={{ background: 'radial-gradient(circle, #C9A24B 0%, transparent 60%)' }}
            />

            <div className="relative grid lg:grid-cols-[1.4fr_1fr] gap-6 p-7 lg:p-10">
              {/* Left content */}
              <div>
                <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 border border-white/15 backdrop-blur-sm">
                  <Sparkles size={12} className="text-gold-light" />
                  <span className="text-[10px] uppercase tracking-[0.18em] font-semibold text-white/85">
                    {t('client_dashboard.client_space')}
                  </span>
                </span>

                <h1 className="mt-4 text-3xl lg:text-4xl font-display font-extrabold tracking-tight text-balance">
                  {greeting},{' '}
                  <span className="bg-gradient-to-r from-primary-300 via-primary to-gold bg-clip-text text-transparent">
                    {user?.username ?? t('client_dashboard.dear_client')}
                  </span>
                </h1>
                <p className="mt-2 text-white/65 max-w-md text-pretty">
                  {t('client_dashboard.subtitle')}
                </p>

                <div className="mt-6 flex flex-wrap gap-3">
                  <button
                    onClick={() => navigate(questionnairePath)}
                    className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white text-amber-800 font-semibold text-sm hover:bg-primary hover:text-white transition-all duration-300 shadow-soft-lift hover:shadow-glow-red hover:-translate-y-0.5"
                  >
                    <ClipboardList size={16} />
                    {t('client_dashboard.btn_complete_profile')}
                  </button>
                  <button
                    onClick={() => navigate('/client/profile')}
                    className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/10 text-white border border-white/20 backdrop-blur-sm font-semibold text-sm hover:bg-white/15 transition-all"
                  >
                    <User size={16} />
                    {t('client_dashboard.btn_my_profile')}
                  </button>
                </div>
              </div>

              {/* Right — segment card */}
              {!loading && profile?.segment_label && (
                <motion.div
                  initial={{ opacity: 0, x: 24 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.3 }}
                  className="relative bg-white/8 border border-white/15 backdrop-blur-xl rounded-2xl p-5 lg:self-end"
                >
                  <div className="flex items-center gap-2 text-gold-light text-[10px] uppercase tracking-[0.18em] font-bold">
                    <ShieldCheck size={12} />
                    {t('client_dashboard.segment_ia')}
                  </div>
                  <p className="mt-2 text-2xl font-display font-extrabold tracking-tight text-balance">
                    {profile.segment_label}
                  </p>
                  <p className="mt-1 text-white/65 text-sm">
                    {t('client_dashboard.segment_analyzed')}
                  </p>
                  <div className="mt-4 pt-4 border-t border-white/10 flex items-center justify-between">
                    <div>
                      <p className="text-[10px] uppercase tracking-widest text-white/45">{t('client_dashboard.completion')}</p>
                      <p className="text-xl font-display font-extrabold tabular-nums">{profile.completion_pct ?? 0}%</p>
                    </div>
                    <div className="w-20 h-20 relative">
                      <svg className="w-full h-full -rotate-90" viewBox="0 0 36 36">
                        <circle cx="18" cy="18" r="15" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="3" />
                        <motion.circle
                          cx="18" cy="18" r="15" fill="none" stroke="url(#dashboard-grad)" strokeWidth="3"
                          strokeLinecap="round" strokeDasharray="94.25"
                          initial={{ strokeDashoffset: 94.25 }}
                          animate={{ strokeDashoffset: 94.25 - (94.25 * (profile.completion_pct ?? 0)) / 100 }}
                          transition={{ duration: 1.4, ease: 'easeOut' }}
                        />
                        <defs>
                          <linearGradient id="dashboard-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stopColor="#F19298" />
                            <stop offset="60%" stopColor="#C8102E" />
                            <stop offset="100%" stopColor="#C9A24B" />
                          </linearGradient>
                        </defs>
                      </svg>
                    </div>
                  </div>
                </motion.div>
              )}
            </div>
          </motion.section>

          {/* ═══════════════════════════════ KPIs */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)}
            </div>
          ) : error ? (
            <div className="bg-primary-50 border border-primary-200 rounded-2xl p-6 text-center">
              <p className="text-primary-700 font-medium mb-3">{error}</p>
              <button onClick={fetchData} className="btn-primary px-4 py-2 text-sm">{t('common.retry')}</button>
            </div>
          ) : (
            <>
              <motion.div variants={fadeUp} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <KpiTile
                  icon={Wallet} accent="blue" label={t('client_dashboard.kpi_savings')}
                  value={profile?.capacite_epargne ? formatDT(profile.capacite_epargne) : '—'}
                />
                <KpiTile
                  icon={TrendingUp} accent="red" label={t('client_dashboard.kpi_charges')}
                  value={profile?.charges_mensuelles ? formatDT(profile.charges_mensuelles) : '—'}
                />
                <KpiTile
                  icon={Star} accent="gold" label={t('client_dashboard.kpi_recos')}
                  value={`${recommendations.length}`}
                  hint={t('client_dashboard.accepted_one', { count: acceptedCount })}
                />
                <KpiTile
                  icon={Target} accent="blue" label={t('client_dashboard.kpi_risk')}
                  value={profile?.tolerance_risque ? translateToleranceRisque(profile.tolerance_risque) : '—'}
                />
              </motion.div>

              {/* ═══════════════════════════════ Recommandations */}
              <motion.section variants={fadeUp} id="recommendations">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h2 className="text-xl font-display font-extrabold text-amber-800 tracking-tight flex items-center gap-2">
                      <span className="w-1 h-6 rounded-full bg-gradient-to-b from-primary to-primary-dark" />
                      {t('client_dashboard.section_recos')}
                    </h2>
                    <p className="text-sm text-slate-500 mt-0.5 ml-3">
                      {t('client_dashboard.recos_subtitle')}
                    </p>
                  </div>
                  <button
                    onClick={() => navigate('/client/products/21')}
                    className="hidden sm:inline-flex items-center gap-1.5 text-sm font-semibold text-amber-800 hover:text-primary transition-colors link-underline"
                  >
                    {t('client_dashboard.see_catalog')}
                    <ArrowRight size={14} />
                  </button>
                </div>

                {recommendations.length === 0 ? (
                  <div className="bg-white rounded-2xl border border-slate-100 shadow-soft-lift p-10 text-center">
                    <div className="w-16 h-16 mx-auto rounded-2xl bg-primary-50 flex items-center justify-center mb-4">
                      <Sparkles size={28} className="text-primary" />
                    </div>
                    <p className="text-amber-800 font-display font-bold text-lg mb-1">
                      {t('client_dashboard.no_reco_title')}
                    </p>
                    <p className="text-slate-500 mb-5 text-sm">
                      {t('client_dashboard.no_reco_subtitle')}
                    </p>
                    <button onClick={() => navigate(questionnairePath)} className="btn-primary px-6 py-3">
                      {t('client_dashboard.btn_start_questionnaire')}
                      <ArrowRight size={16} />
                    </button>
                  </div>
                ) : (
                  <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
                    {recommendations.map((reco, idx) => (
                      <motion.article
                        key={reco.id}
                        variants={fadeUp}
                        whileHover={{ y: -4 }}
                        transition={{ type: 'spring', stiffness: 300, damping: 24 }}
                        className="group relative bg-white rounded-2xl border border-slate-100 shadow-soft-lift overflow-hidden hover:shadow-card-hover transition-shadow duration-300"
                      >
                        {/* Top gradient bar */}
                        <div className="h-1 w-full bg-gradient-to-r from-primary via-primary-dark to-amber-800" />

                        {/* Header */}
                        <div className="p-5 pb-3 flex items-start justify-between gap-2">
                          <div className="min-w-0">
                            <div className="flex items-center gap-2 mb-1.5">
                              <span className="inline-flex items-center justify-center w-5 h-5 rounded-md bg-amber-800 text-white text-[10px] font-bold tabular-nums">
                                {idx + 1}
                              </span>
                              <p className="text-[10px] uppercase tracking-[0.16em] text-slate-500 font-bold">
                                {translateProductType(reco.product.type)}
                              </p>
                            </div>
                            <h3 className="font-display font-extrabold text-amber-800 text-base leading-tight">
                              {getLocalized(reco.product.nom)}
                            </h3>
                          </div>
                          <StatusBadge status={reco.statut} />
                        </div>

                        {/* Score */}
                        <div className="px-5 pb-3">
                          <div className="flex items-center justify-between text-xs text-slate-500 mb-1.5">
                            <span className="font-medium">{t('client_dashboard.relevance_score')}</span>
                            <span className="font-bold text-primary tabular-nums">
                              {Math.round(reco.score_relevance * 100)}%
                            </span>
                          </div>
                          <ScoreBar score={reco.score_relevance} />
                        </div>

                        {/* Justification */}
                        <div className="px-5 pb-4">
                          <div className="bg-slate-50 border border-slate-100 rounded-xl p-3">
                            <p className="text-xs text-slate-600 leading-relaxed line-clamp-3 italic">
                              « {reco.justification} »
                            </p>
                          </div>
                        </div>

                        {/* Actions */}
                        <div className="px-5 pb-5 space-y-2">
                          {reco.statut === 'pending' && (
                            <div className="grid grid-cols-2 gap-2">
                              <button
                                onClick={() => handleFeedback(reco.id, 'accept')}
                                disabled={submitting === reco.id}
                                className="flex items-center justify-center gap-1.5 bg-emerald-50 hover:bg-emerald-500 text-emerald-700 hover:text-white text-xs font-semibold py-2 rounded-lg transition-all duration-200 border border-emerald-200 hover:border-emerald-500 disabled:opacity-50 disabled:cursor-not-allowed"
                              >
                                <CheckCircle size={13} /> {t('client_dashboard.btn_accept')}
                              </button>
                              <button
                                onClick={() => setConfirmReject(reco.id)}
                                disabled={submitting === reco.id}
                                className="flex items-center justify-center gap-1.5 bg-primary-50 hover:bg-primary text-primary-700 hover:text-white text-xs font-semibold py-2 rounded-lg transition-all duration-200 border border-primary-200 hover:border-primary disabled:opacity-50 disabled:cursor-not-allowed"
                              >
                                <XCircle size={13} /> {t('client_dashboard.btn_reject')}
                              </button>
                            </div>
                          )}
                          <button
                            onClick={() => navigate(`/client/products/${reco.product.id}`)}
                            className="w-full inline-flex items-center justify-center gap-1.5 text-xs font-bold text-amber-800 hover:text-primary py-1.5 transition-colors group/btn"
                          >
                            {t('client_dashboard.btn_see_product')}
                            <ArrowRight size={13} className="group-hover/btn:translate-x-0.5 transition-transform" />
                          </button>
                        </div>

                        {/* Decorative corner */}
                        <div className="absolute -top-12 -right-12 w-32 h-32 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"
                             style={{ background: 'radial-gradient(circle, rgba(200,16,46,0.12) 0%, transparent 70%)' }} />
                      </motion.article>
                    ))}
                  </div>
                )}
              </motion.section>

              {/* ═══════════════════════════════ Bottom — profile summary + quick actions */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                {/* Profile snapshot */}
                <motion.div variants={fadeUp} className="lg:col-span-2 card-accent">
                  <div className="flex items-center justify-between mb-4">
                    <h2 className="text-base font-display font-extrabold text-amber-800 flex items-center gap-2">
                      <User size={18} className="text-primary" />
                      {t('client_dashboard.profile_title')}
                    </h2>
                    <button
                      onClick={() => navigate('/client/profile')}
                      className="text-xs font-semibold text-amber-800 hover:text-primary link-underline"
                    >
                      {t('client_dashboard.btn_edit')}
                    </button>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-5">
                    <SnapshotItem
                      label={t('client_dashboard.segment_ia_label')}
                      value={profile?.segment_label ? (
                        <span className="pill bg-gradient-to-r from-amber-800 to-amber-900 text-white">
                          <ShieldCheck size={11} /> {profile.segment_label}
                        </span>
                      ) : <span className="text-sm text-slate-400">{t('client_dashboard.not_determined')}</span>}
                    />
                    <SnapshotItem
                      label={t('client_dashboard.risk_label')}
                      value={profile?.tolerance_risque ? <RiskPill risk={profile.tolerance_risque} /> : <span className="text-sm text-slate-400">—</span>}
                    />
                    <SnapshotItem
                      label={t('client_dashboard.savings_label')}
                      value={<p className="text-base font-display font-extrabold text-elegant-black tracking-tight">
                        {profile?.capacite_epargne ? formatDT(profile.capacite_epargne) : '—'}
                      </p>}
                    />
                  </div>

                  {/* Completion */}
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <p className="text-[11px] uppercase font-bold tracking-[0.14em] text-slate-500">
                        {t('client_dashboard.profile_completion')}
                      </p>
                      <span className="text-sm font-extrabold text-amber-800 tabular-nums">
                        {profile?.completion_pct ?? 0}%
                      </span>
                    </div>
                    <div className="relative h-2.5 bg-slate-100 rounded-full overflow-hidden">
                      <motion.div
                        className="absolute inset-y-0 left-0 bg-gradient-to-r from-amber-800 via-primary to-gold rounded-full shadow-[0_0_12px_rgba(200,16,46,0.4)]"
                        initial={{ width: 0 }}
                        animate={{ width: `${profile?.completion_pct ?? 0}%` }}
                        transition={{ duration: 1.2, ease: [0.22, 1, 0.36, 1] }}
                      />
                    </div>
                    {(profile?.completion_pct ?? 0) < 100 && (
                      <div className="mt-4 p-3 bg-amber-50 rounded-xl text-xs text-amber-800">
                        <p className="font-bold mb-1">Informations manquantes :</p>
                        <ul className="list-disc list-inside">
                          {profile?.missing_fields.map(f => <li key={f}>{MISSING_FIELDS_MAP[f] || f}</li>)}
                        </ul>
                        <button
                          onClick={() => navigate(questionnairePath)}
                          className="mt-3 inline-flex items-center gap-1 text-xs font-bold text-primary hover:underline"
                        >
                          <ClipboardList size={12} /> {t('client_dashboard.btn_complete_cta')}
                          <ArrowRight size={12} />
                        </button>
                      </div>
                    )}
                  </div>
                </motion.div>

                {/* Quick actions */}
                <motion.div variants={fadeUp} className="card-premium">
                  <h2 className="text-base font-display font-extrabold text-amber-800 mb-4 flex items-center gap-2">
                    <Sparkles size={18} className="text-gold" />
                    {t('client_dashboard.quick_actions')}
                  </h2>
                  <div className="space-y-2">
                    <QuickAction
                      icon={User} label={t('client_dashboard.action_update_profile')}
                      onClick={() => navigate('/client/profile')} tone="blue"
                    />
                    <QuickAction
                      icon={ClipboardList} label={t('client_dashboard.action_redo_questionnaire')}
                      onClick={() => navigate(questionnairePath)} tone="red"
                    />
                    <QuickAction
                      icon={Package} label={t('client_dashboard.action_explore_catalog')}
                      onClick={() => navigate('/client/products/21')} tone="gold"
                    />
                  </div>
                </motion.div>
              </div>
            </>
          )}
        </motion.div>
      </PageTransition>
    </SidebarLayout>
  )
}

/* ─────────── Helper components ─────────── */

function KpiTile({
  icon: Icon, accent, label, value, hint,
}: {
  icon: typeof Wallet
  accent: 'red' | 'blue' | 'gold' | 'green'
  label: string
  value: string | number
  hint?: string
}) {
  const tones = {
    red:   { bar: 'from-primary to-primary-dark',     bg: 'bg-primary-50 text-primary',     icon: 'bg-gradient-to-br from-primary to-primary-dark' },
    blue:  { bar: 'from-amber-800 to-amber-900', bg: 'bg-amber-800/10 text-amber-800', icon: 'bg-gradient-to-br from-amber-800 to-amber-900' },
    gold:  { bar: 'from-gold to-gold-dark',           bg: 'bg-gold/10 text-gold-dark',      icon: 'bg-gradient-to-br from-gold to-gold-dark' },
    green: { bar: 'from-emerald-400 to-emerald-600',  bg: 'bg-emerald-50 text-emerald-700', icon: 'bg-gradient-to-br from-emerald-400 to-emerald-600' },
  }[accent]

  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ type: 'spring', stiffness: 300, damping: 22 }}
      className="group relative bg-white rounded-2xl border border-slate-100 shadow-soft-lift overflow-hidden hover:shadow-card-hover transition-shadow"
    >
      <span className={`absolute left-0 top-4 bottom-4 w-1 rounded-r bg-gradient-to-b ${tones.bar}`} />
      <div className="absolute -top-12 -right-12 w-32 h-32 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500"
           style={{ background: `radial-gradient(circle, rgba(200,16,46,0.10) 0%, transparent 70%)` }} />
      <div className="relative p-5">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0 flex-1">
            <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-slate-500">{label}</p>
            <p className="mt-1.5 text-2xl font-display font-extrabold text-elegant-black tracking-tight truncate">
              {value}
            </p>
            {hint && <p className="text-[11px] text-slate-500 mt-1">{hint}</p>}
          </div>
          <div className={`flex-shrink-0 w-11 h-11 rounded-xl ${tones.icon} flex items-center justify-center text-white shadow-[0_6px_16px_-6px_rgba(11,18,32,0.4)] group-hover:scale-110 group-hover:rotate-3 transition-transform duration-300`}>
            <Icon size={20} strokeWidth={2.3} />
          </div>
        </div>
      </div>
    </motion.div>
  )
}

function SnapshotItem({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div>
      <p className="text-[10px] uppercase font-bold tracking-[0.14em] text-slate-500 mb-1.5">{label}</p>
      <div>{value}</div>
    </div>
  )
}

function QuickAction({
  icon: Icon, label, onClick, tone,
}: {
  icon: typeof User
  label: string
  onClick: () => void
  tone: 'red' | 'blue' | 'gold'
}) {
  const tones = {
    red:  'bg-primary-50 text-primary group-hover:bg-primary group-hover:text-white',
    blue: 'bg-amber-800/10 text-amber-800 group-hover:bg-amber-800 group-hover:text-white',
    gold: 'bg-gold/10 text-gold-dark group-hover:bg-gold group-hover:text-white',
  }[tone]

  return (
    <button
      onClick={onClick}
      className="group w-full flex items-center gap-3 p-3 rounded-xl border border-transparent hover:border-slate-200 hover:bg-slate-50 transition-all text-left"
    >
      <span className={`w-9 h-9 rounded-lg flex items-center justify-center transition-colors ${tones}`}>
        <Icon size={16} strokeWidth={2.3} />
      </span>
      <span className="text-sm font-semibold text-elegant-black flex-1">{label}</span>
      <ArrowRight size={14} className="text-slate-400 group-hover:text-amber-800 group-hover:translate-x-0.5 transition-all" />
    </button>
  )
}
