import { useEffect, useState, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowLeft, User, Briefcase, TrendingUp, Star,
  Target, History, MessageSquarePlus, Trash2, StickyNote, Send, GitCompareArrows,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ScoreBar from '../../components/ScoreBar'
import StatusBadge from '../../components/StatusBadge'
import ProductTypeIcon from '../../components/ProductTypeIcon'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'
import {
  formatDT, formatDateFR,
  translateSituationFamiliale, translateSituationPro, translateToleranceRisque, translateProductType, getInitials,
} from '../../utils/format'
import { useLocalized } from '../../hooks/useLocalized'

interface ClientUser  { id: number; username: string; email: string; is_active: boolean; date_joined?: string }
interface FinancialProfile {
  date_naissance: string | null; situation_familiale: string; situation_pro: string
  nb_enfants: number; revenus_net: number | string; capacite_epargne: number
  charges_mensuelles: number; tolerance_risque: 'low' | 'medium' | 'high'
  produits_detenus: string[]; projets: string[]; priorites: string[]
  segment_label: string | null; completion_pct: number
}
interface RecoItem { id: number; product: { id: number; nom: string | Record<string, string>; type: string }; score_relevance: number; justification: string; statut: 'pending' | 'accepted' | 'rejected'; date_generation: string }
interface Engagement { total: number; accepted: number; rejected: number; pending: number; acceptance_rate: number | null }
interface ClientDetailData { client: ClientUser; financial_profile: FinancialProfile | null; top_recommendations: RecoItem[]; recommendation_history?: RecoItem[]; engagement?: Engagement }

const riskColor: Record<string, string> = {
  low:    'bg-green-100 text-green-700',
  medium: 'bg-amber-100 text-amber-700',
  high:   'bg-red-100 text-primary',
}

function Section({ title, icon: Icon, children }: { title: string; icon: typeof User; children: React.ReactNode }) {
  return (
    <div className="bg-white rounded-2xl shadow border border-modern-gray p-5 space-y-4">
      <div className="flex items-center gap-2 pb-2 border-b border-modern-gray">
        <Icon size={16} className="text-amber-800" />
        <h3 className="text-sm font-bold text-amber-800">{title}</h3>
      </div>
      {children}
    </div>
  )
}

function InfoPair({ label, value }: { label: string; value?: string | number | null }) {
  return (
    <div>
      <p className="text-xs text-gray-500">{label}</p>
      <p className="text-sm font-medium text-elegant-black mt-0.5">{value ?? '—'}</p>
    </div>
  )
}

function SkeletonDetail() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
      {[1, 2, 3, 4].map((i) => (
        <div key={i} className="bg-white rounded-2xl p-5 shadow animate-pulse space-y-3">
          <div className="h-5 bg-gray-200 rounded w-1/3" />
          <div className="space-y-2">
            {[1, 2, 3].map((j) => <div key={j} className="h-4 bg-gray-100 rounded w-full" />)}
          </div>
        </div>
      ))}
    </div>
  )
}

interface ClientNote {
  id: number
  content: string
  created_at: string
  updated_at: string
}

interface SegmentChange {
  id: number
  previous_segment: string | null
  new_segment: string
  changed_at: string
}

export default function AdvisorClientDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t } = useTranslation()
  const { getLocalized } = useLocalized()

  const [data, setData] = useState<ClientDetailData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Évolution du segment ML
  const [segmentHistory, setSegmentHistory] = useState<SegmentChange[]>([])

  // CRM Notes
  const [notes, setNotes] = useState<ClientNote[]>([])
  const [noteInput, setNoteInput] = useState('')
  const [addingNote, setAddingNote] = useState(false)
  const noteRef = useRef<HTMLTextAreaElement>(null)

  // Recommandation manuelle
  const [products, setProducts] = useState<{ id: number; nom: string; type: string }[]>([])
  const [manualProductId, setManualProductId] = useState('')
  const [manualJustification, setManualJustification] = useState('')
  const [sendingReco, setSendingReco] = useState(false)

  async function fetchClient() {
    if (!id) return
    setLoading(true)
    setError('')
    try {
      const res = await adminApi.advisorClientDetail(Number(id))
      setData(res.data)
    } catch {
      setError(t('client_detail.error_load'))
      push(t('common.error_generic'), 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchClient() }, [id])

  useEffect(() => {
    if (id) {
      adminApi.getClientNotes(Number(id))
        .then((r) => setNotes(r.data))
        .catch(() => {})
      adminApi.getClientSegmentHistory(Number(id))
        .then((r) => setSegmentHistory(r.data))
        .catch(() => {})
    }
  }, [id])

  useEffect(() => {
    adminApi.listActiveProducts()
      .then((r) => setProducts(r.data?.results ?? r.data))
      .catch(() => {})
  }, [])

  async function handleAddNote() {
    const content = noteInput.trim()
    if (!content || !id) return
    setAddingNote(true)
    try {
      const res = await adminApi.addClientNote(Number(id), content)
      setNotes((prev) => [res.data, ...prev])
      setNoteInput('')
      push(t('advisor_notes.toast_added'), 'success')
    } catch {
      push(t('advisor_notes.toast_err'), 'error')
    } finally {
      setAddingNote(false)
    }
  }

  async function handleManualRecommend() {
    if (!id || !manualProductId || !manualJustification.trim()) return
    setSendingReco(true)
    try {
      await adminApi.pushManualRecommendation(Number(id), Number(manualProductId), manualJustification.trim())
      setManualProductId('')
      setManualJustification('')
      push('Recommandation envoyée avec succès.', 'success')
      fetchClient()
    } catch {
      push('Erreur lors de l\'envoi de la recommandation.', 'error')
    } finally {
      setSendingReco(false)
    }
  }

  async function handleDeleteNote(noteId: number) {
    if (!id) return
    try {
      await adminApi.deleteClientNote(Number(id), noteId)
      setNotes((prev) => prev.filter((n) => n.id !== noteId))
      push(t('advisor_notes.toast_deleted'), 'success')
    } catch {
      push(t('advisor_notes.toast_err'), 'error')
    }
  }

  const profile    = data?.financial_profile ?? null
  const client     = data?.client ?? null
  const recos      = data?.top_recommendations ?? []
  const history    = data?.recommendation_history ?? []
  const engagement = data?.engagement ?? null

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="max-w-5xl mx-auto pb-10 space-y-5">

          <div className="flex items-center justify-between">
            <button
              onClick={() => navigate('/advisor/portfolio')}
              className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-amber-800 transition-colors no-print"
            >
              <ArrowLeft size={16} /> {t('client_detail.btn_back')}
            </button>
            {data && client && (
              <button
                onClick={() => window.print()}
                className="no-print flex items-center gap-1.5 text-sm border border-modern-gray rounded-xl px-3 py-1.5 bg-white hover:bg-surface transition-colors text-gray-600"
              >
                <span>⬇</span> Télécharger PDF
              </button>
            )}
          </div>

          {loading ? (
            <SkeletonDetail />
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
              <p className="text-primary font-medium mb-3">{error}</p>
              <button onClick={fetchClient} className="btn-primary px-4 py-2 text-sm">{t('client_detail.btn_retry')}</button>
            </div>
          ) : data && client ? (
            <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-5">

              {/* Client header card */}
              <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-5">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-amber-800 to-primary flex items-center justify-center text-white text-lg font-bold flex-shrink-0">
                    {getInitials(client.username)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h1 className="text-lg font-bold text-amber-800">{client.username}</h1>
                      <StatusBadge status={client.is_active ? 'active' : 'inactive'} />
                    </div>
                    <p className="text-sm text-gray-500 mt-0.5">{client.email}</p>
                    {profile?.segment_label && (
                      <span className="inline-flex items-center mt-2 px-3 py-1 rounded-full text-xs font-semibold bg-amber-800 text-white">
                        {profile.segment_label}
                      </span>
                    )}
                  </div>
                  {profile && (
                    <div className="hidden sm:flex flex-col items-end gap-1">
                      <p className="text-xs text-gray-500">{t('profile_page.section_financial')}</p>
                      <p className="text-2xl font-bold text-amber-800">{profile.completion_pct ?? 0}%</p>
                      <div className="w-24 h-1.5 bg-modern-gray rounded-full overflow-hidden">
                        <motion.div
                          className="h-full rounded-full bg-gradient-to-r from-amber-800 to-primary"
                          initial={{ width: 0 }}
                          animate={{ width: `${profile.completion_pct ?? 0}%` }}
                          transition={{ duration: 1, ease: 'easeOut' }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              </div>

              {/* 2-column layout */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
                <div className="space-y-4">

                  <Section title={t('client_detail.section_identity')} icon={User}>
                    <div className="grid grid-cols-2 gap-3">
                      <InfoPair label={t('client_detail.username')} value={client.username} />
                      <InfoPair label={t('client_detail.email')} value={client.email} />
                      <InfoPair label={t('client_detail.dob')} value={profile?.date_naissance ?? '—'} />
                      <InfoPair label={t('client_detail.member_since')} value={client.date_joined ? formatDateFR(client.date_joined) : '—'} />
                    </div>
                  </Section>

                  <Section title={t('client_detail.section_situation')} icon={Briefcase}>
                    <div className="grid grid-cols-2 gap-3">
                      <InfoPair label={t('client_detail.family_status')} value={profile?.situation_familiale ? translateSituationFamiliale(profile.situation_familiale) : '—'} />
                      <InfoPair label={t('client_detail.job_status')}    value={profile?.situation_pro ? translateSituationPro(profile.situation_pro) : '—'} />
                      <InfoPair label={t('client_detail.children')}      value={profile?.nb_enfants?.toString() ?? '—'} />
                      <InfoPair label={t('client_detail.income')}        value={profile?.revenus_net ? formatDT(typeof profile.revenus_net === 'string' ? parseFloat(profile.revenus_net) : profile.revenus_net) : '—'} />
                    </div>
                  </Section>

                  {profile ? (
                    <>
                      <Section title={t('client_detail.section_financial')} icon={TrendingUp}>
                        <div className="grid grid-cols-2 gap-3">
                          <InfoPair label={t('client_detail.savings')} value={profile.capacite_epargne  ? formatDT(profile.capacite_epargne)  : '—'} />
                          <InfoPair label={t('client_detail.charges')} value={profile.charges_mensuelles ? formatDT(profile.charges_mensuelles) : '—'} />
                          <div className="col-span-2">
                            <p className="text-xs text-gray-500 mb-1">{t('client_detail.risk')}</p>
                            {profile.tolerance_risque ? (
                              <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium ${riskColor[profile.tolerance_risque]}`}>
                                {translateToleranceRisque(profile.tolerance_risque)}
                              </span>
                            ) : <p className="text-sm text-gray-400">—</p>}
                          </div>
                        </div>
                        {profile.produits_detenus?.length > 0 && (
                          <div>
                            <p className="text-xs text-gray-500 mb-1.5">{t('client_detail.products_held')}</p>
                            <div className="flex flex-wrap gap-1.5">
                              {profile.produits_detenus.map((p) => (
                                <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-blue-50 text-blue-700 capitalize">{p.replace(/_/g, ' ')}</span>
                              ))}
                            </div>
                          </div>
                        )}
                        {profile.projets?.length > 0 && (
                          <div>
                            <p className="text-xs text-gray-500 mb-1.5">{t('client_detail.projects')}</p>
                            <div className="flex flex-wrap gap-1.5">
                              {profile.projets.map((p) => (
                                <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-purple-50 text-purple-700 capitalize">{p.replace(/_/g, ' ')}</span>
                              ))}
                            </div>
                          </div>
                        )}
                        {profile.priorites?.length > 0 && (
                          <div>
                            <p className="text-xs text-gray-500 mb-1.5 flex items-center gap-1">
                              <Target size={11} /> {t('client_detail.priorities')}
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {profile.priorites.map((p) => (
                                <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-amber-50 text-amber-700 capitalize">{p.replace(/_/g, ' ')}</span>
                              ))}
                            </div>
                          </div>
                        )}
                      </Section>

                      {engagement && engagement.total > 0 && (
                        <Section title={t('client_detail.section_engagement')} icon={Target}>
                          <div className="grid grid-cols-4 gap-2 text-center">
                            <div className="p-2 rounded-lg bg-surface">
                              <p className="text-xs text-gray-500">{t('client_detail.total')}</p>
                              <p className="text-lg font-bold text-amber-800">{engagement.total}</p>
                            </div>
                            <div className="p-2 rounded-lg bg-emerald-50">
                              <p className="text-xs text-emerald-700">{t('client_detail.accepted')}</p>
                              <p className="text-lg font-bold text-emerald-700">{engagement.accepted}</p>
                            </div>
                            <div className="p-2 rounded-lg bg-red-50">
                              <p className="text-xs text-primary">{t('client_detail.rejected')}</p>
                              <p className="text-lg font-bold text-primary">{engagement.rejected}</p>
                            </div>
                            <div className="p-2 rounded-lg bg-amber-50">
                              <p className="text-xs text-amber-700">{t('client_detail.pending')}</p>
                              <p className="text-lg font-bold text-amber-700">{engagement.pending}</p>
                            </div>
                          </div>
                          {engagement.acceptance_rate !== null && (
                            <div className="mt-3 pt-3 border-t border-modern-gray">
                              <div className="flex items-center justify-between text-xs">
                                <span className="text-gray-500">{t('client_detail.acceptance_rate')}</span>
                                <span className={`font-bold ${engagement.acceptance_rate >= 70 ? 'text-emerald-600' : engagement.acceptance_rate < 30 ? 'text-primary' : 'text-amber-600'}`}>
                                  {engagement.acceptance_rate}%
                                </span>
                              </div>
                              <div className="mt-1 h-1.5 bg-modern-gray rounded-full overflow-hidden">
                                <motion.div
                                  className={`h-full rounded-full ${engagement.acceptance_rate >= 70 ? 'bg-emerald-500' : engagement.acceptance_rate < 30 ? 'bg-primary' : 'bg-amber-500'}`}
                                  initial={{ width: 0 }}
                                  animate={{ width: `${engagement.acceptance_rate}%` }}
                                  transition={{ duration: 0.8, ease: 'easeOut' }}
                                />
                              </div>
                            </div>
                          )}
                        </Section>
                      )}
                    </>
                  ) : (
                    <div className="bg-amber-50 border border-amber-200 rounded-2xl p-4 text-sm text-amber-700">
                      {t('client_detail.no_profile')}
                    </div>
                  )}
                </div>

                {/* Right column */}
                <div className="space-y-4">
                  <Section title={t('client_detail.section_ml')} icon={Star}>
                    {recos.length === 0 ? (
                      <div className="py-6 text-center">
                        <Star size={32} className="text-modern-gray mx-auto mb-2" />
                        <p className="text-sm text-gray-400">{t('client_detail.no_questionnaire')}</p>
                      </div>
                    ) : (
                      <div className="space-y-4">
                        {recos.map((reco, idx) => (
                          <motion.div
                            key={reco.id}
                            initial={{ opacity: 0, x: 10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: idx * 0.08 }}
                            className="p-3 rounded-xl bg-surface border border-modern-gray space-y-2"
                          >
                            <div className="flex items-start gap-2 justify-between">
                              <div className="flex items-center gap-2">
                                <ProductTypeIcon type={reco.product.type as any} size="sm" />
                                <p className="text-sm font-semibold text-amber-800 leading-snug">{getLocalized(reco.product.nom)}</p>
                              </div>
                              <StatusBadge status={reco.statut} />
                            </div>
                            <div>
                              <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                                <span>{t('client_detail.score')}</span>
                                <span className="font-bold text-gold">{Math.round(reco.score_relevance * 100)}%</span>
                              </div>
                              <ScoreBar score={reco.score_relevance} />
                            </div>
                            <p className="text-xs text-gray-500 line-clamp-2 italic">{reco.justification}</p>
                          </motion.div>
                        ))}
                      </div>
                    )}
                  </Section>

                  {/* Évolution du segment ML */}
                  <Section title={t('segment_history.title')} icon={GitCompareArrows}>
                    {segmentHistory.length === 0 ? (
                      <p className="text-sm text-gray-400 text-center py-4">{t('segment_history.empty')}</p>
                    ) : (
                      <div className="space-y-3">
                        {segmentHistory.map((change, idx) => (
                          <motion.div
                            key={change.id}
                            initial={{ opacity: 0, x: 10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: idx * 0.06 }}
                            className="flex items-start gap-3"
                          >
                            <div className="flex flex-col items-center flex-shrink-0 pt-1">
                              <span className={`w-2.5 h-2.5 rounded-full ${idx === 0 ? 'bg-amber-800' : 'bg-modern-gray'}`} />
                              {idx < segmentHistory.length - 1 && <span className="w-px h-8 bg-modern-gray" />}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center gap-2 flex-wrap text-sm">
                                {change.previous_segment ? (
                                  <>
                                    <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-500 line-through">{change.previous_segment}</span>
                                    <span className="text-gray-400">→</span>
                                  </>
                                ) : (
                                  <span className="text-xs text-gray-400 italic">{t('segment_history.initial')}</span>
                                )}
                                <span className="px-2 py-0.5 rounded-full text-xs font-semibold bg-amber-800 text-white">{change.new_segment}</span>
                              </div>
                              <p className="text-[10px] text-gray-400 mt-1">{formatDateFR(change.changed_at)}</p>
                            </div>
                          </motion.div>
                        ))}
                      </div>
                    )}
                  </Section>
                </div>
              </div>

              {history.length > 0 && (
                <Section title={t('client_detail.history_title', { count: history.length })} icon={History}>
                  <div className="overflow-x-auto -mx-2 px-2">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="text-xs text-gray-500 uppercase tracking-wide border-b border-modern-gray">
                          <th className="text-left py-2 pr-3">{t('client_detail.col_date')}</th>
                          <th className="text-left py-2 pr-3">{t('client_detail.col_product')}</th>
                          <th className="text-left py-2 pr-3">{t('client_detail.col_type')}</th>
                          <th className="text-right py-2 pr-3">{t('client_detail.col_score')}</th>
                          <th className="text-left py-2 pr-3">{t('client_detail.col_status')}</th>
                          <th className="text-left py-2">{t('client_detail.col_justification')}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-modern-gray">
                        {history.map((reco) => (
                          <tr key={reco.id} className="hover:bg-surface transition-colors">
                            <td className="py-2 pr-3 text-xs text-gray-500 whitespace-nowrap">{formatDateFR(reco.date_generation)}</td>
                            <td className="py-2 pr-3 font-medium text-amber-800">
                              <div className="flex items-center gap-2">
                                <ProductTypeIcon type={reco.product.type as any} size="sm" />
                                <span>{getLocalized(reco.product.nom)}</span>
                              </div>
                            </td>
                            <td className="py-2 pr-3 text-xs text-gray-500 capitalize">{reco.product.type}</td>
                            <td className="py-2 pr-3 text-right font-bold text-gold">{Math.round(reco.score_relevance * 100)}%</td>
                            <td className="py-2 pr-3"><StatusBadge status={reco.statut} /></td>
                            <td className="py-2 text-xs text-gray-500 italic max-w-md"><span className="line-clamp-2">{reco.justification}</span></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Section>
              )}

              {/* Recommandation manuelle */}
              <Section title={t('advisor_notes.reco_section_title') || "Recommandation manuelle"} icon={Send}>
                <div className="space-y-3">
                  <div>
                    <label className="text-xs text-gray-500 block mb-1">{t('advisor_notes.product_label')}</label>
                    <select
                      value={manualProductId}
                      onChange={(e) => setManualProductId(e.target.value)}
                      className="form-input text-sm"
                    >
                      <option value="">— {t('advisor_notes.select_product')} —</option>
                      {products.map((p) => (
                        <option key={p.id} value={p.id}>{getLocalized(p.nom)} ({translateProductType(p.type)})</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-xs text-gray-500 block mb-1">{t('advisor_notes.justification_label')}</label>
                    <textarea
                      value={manualJustification}
                      onChange={(e) => setManualJustification(e.target.value)}
                      rows={3}
                      placeholder={t('advisor_notes.justification_placeholder')}
                      className="form-input resize-none text-sm"
                    />
                  </div>
                  <button
                    onClick={handleManualRecommend}
                    disabled={sendingReco || !manualProductId || !manualJustification.trim()}
                    className="flex items-center gap-2 btn-primary px-4 py-2 text-sm disabled:opacity-50"
                  >
                    <Send size={14} />
                    {sendingReco ? t('common.loading') : t('advisor_notes.btn_push')}
                  </button>
                </div>
              </Section>

              {/* CRM Notes */}
              <Section title={t('advisor_notes.section_title')} icon={StickyNote}>
                <div className="space-y-3">
                  <div className="flex gap-2">
                    <textarea
                      ref={noteRef}
                      value={noteInput}
                      onChange={(e) => setNoteInput(e.target.value)}
                      onKeyDown={(e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleAddNote() }}
                      rows={2}
                      placeholder={t('advisor_notes.placeholder')}
                      className="flex-1 form-input resize-none text-sm"
                    />
                    <button
                      onClick={handleAddNote}
                      disabled={addingNote || !noteInput.trim()}
                      className="flex-shrink-0 flex items-center gap-1.5 btn-primary px-4 py-2 text-sm disabled:opacity-50 self-end"
                    >
                      <MessageSquarePlus size={15} />
                      {addingNote ? t('advisor_notes.btn_adding') : t('advisor_notes.btn_add')}
                    </button>
                  </div>
                  {notes.length === 0 ? (
                    <p className="text-sm text-gray-400 text-center py-4">{t('advisor_notes.no_notes')}</p>
                  ) : (
                    <div className="space-y-2">
                      {notes.map((note) => (
                        <motion.div
                          key={note.id}
                          initial={{ opacity: 0, y: -4 }}
                          animate={{ opacity: 1, y: 0 }}
                          className="flex gap-3 p-3 rounded-xl bg-surface border border-modern-gray group"
                        >
                          <div className="flex-1 min-w-0">
                            <p className="text-sm text-gray-700 whitespace-pre-wrap break-words">{note.content}</p>
                            <p className="text-[10px] text-gray-400 mt-1">
                              {new Intl.DateTimeFormat('fr-TN', { day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit', timeZone:'Africa/Tunis' }).format(new Date(note.created_at))}
                            </p>
                          </div>
                          <button
                            onClick={() => handleDeleteNote(note.id)}
                            className="text-gray-300 hover:text-primary transition-colors flex-shrink-0 opacity-0 group-hover:opacity-100"
                          >
                            <Trash2 size={14} />
                          </button>
                        </motion.div>
                      ))}
                    </div>
                  )}
                </div>
              </Section>

            </motion.div>
          ) : null}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
