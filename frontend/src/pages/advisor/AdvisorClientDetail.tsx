import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowLeft, User, Briefcase, TrendingUp, Star,
  Target, History,
} from 'lucide-react'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ScoreBar from '../../components/ScoreBar'
import StatusBadge from '../../components/StatusBadge'
import ProductTypeIcon from '../../components/ProductTypeIcon'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'
import {
  formatDT,
  formatDateFR,
  translateSituationFamiliale,
  translateSituationPro,
  translateToleranceRisque,
  getInitials,
} from '../../utils/format'

interface ClientUser {
  id: number
  username: string
  email: string
  is_active: boolean
  date_joined?: string
}

interface FinancialProfile {
  date_naissance: string | null
  situation_familiale: string
  situation_pro: string
  nb_enfants: number
  revenus_net: number | string
  capacite_epargne: number
  charges_mensuelles: number
  tolerance_risque: 'low' | 'medium' | 'high'
  produits_detenus: string[]
  projets: string[]
  priorites: string[]
  segment_label: string | null
  completion_pct: number
}

interface RecoItem {
  id: number
  product: { id: number; nom: string; type: string }
  score_relevance: number
  justification: string
  statut: 'pending' | 'accepted' | 'rejected'
  date_generation: string
}

interface Engagement {
  total: number
  accepted: number
  rejected: number
  pending: number
  acceptance_rate: number | null
}

interface ClientDetailData {
  client: ClientUser
  financial_profile: FinancialProfile | null
  top_recommendations: RecoItem[]
  recommendation_history?: RecoItem[]
  engagement?: Engagement
}

const riskColor: Record<string, string> = {
  low: 'bg-green-100 text-green-700',
  medium: 'bg-amber-100 text-amber-700',
  high: 'bg-red-100 text-primary',
}

function Section({ title, icon: Icon, children }: { title: string; icon: typeof User; children: React.ReactNode }) {
  return (
    <div className="bg-white rounded-2xl shadow border border-modern-gray p-5 space-y-4">
      <div className="flex items-center gap-2 pb-2 border-b border-modern-gray">
        <Icon size={16} className="text-deep-blue" />
        <h3 className="text-sm font-bold text-deep-blue">{title}</h3>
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

export default function AdvisorClientDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { push } = useToastStore()

  const [data, setData] = useState<ClientDetailData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function fetchClient() {
    if (!id) return
    setLoading(true)
    setError('')
    try {
      const res = await adminApi.advisorClientDetail(Number(id))
      setData(res.data)
    } catch {
      setError('Impossible de charger le dossier client.')
      push('Erreur de chargement', 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchClient() }, [id])

  const profile = data?.financial_profile ?? null
  const client = data?.client ?? null
  const recos = data?.top_recommendations ?? []
  const history = data?.recommendation_history ?? []
  const engagement = data?.engagement ?? null

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="max-w-5xl mx-auto pb-10 space-y-5">

          {/* Back button */}
          <button
            onClick={() => navigate('/advisor/portfolio')}
            className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-deep-blue transition-colors"
          >
            <ArrowLeft size={16} /> Retour au portefeuille
          </button>

          {loading ? (
            <SkeletonDetail />
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
              <p className="text-primary font-medium mb-3">{error}</p>
              <button onClick={fetchClient} className="btn-primary px-4 py-2 text-sm">Réessayer</button>
            </div>
          ) : data && client ? (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-5"
            >
              {/* Client header card */}
              <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-5">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-deep-blue to-primary flex items-center justify-center text-white text-lg font-bold flex-shrink-0">
                    {getInitials(client.username)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h1 className="text-lg font-bold text-deep-blue">{client.username}</h1>
                      <StatusBadge status={client.is_active ? 'active' : 'inactive'} />
                    </div>
                    <p className="text-sm text-gray-500 mt-0.5">{client.email}</p>
                    {profile?.segment_label && (
                      <span className="inline-flex items-center mt-2 px-3 py-1 rounded-full text-xs font-semibold bg-deep-blue text-white">
                        {profile.segment_label}
                      </span>
                    )}
                  </div>
                  {profile && (
                    <div className="hidden sm:flex flex-col items-end gap-1">
                      <p className="text-xs text-gray-500">Complétion profil</p>
                      <p className="text-2xl font-bold text-deep-blue">{profile.completion_pct ?? 0}%</p>
                      <div className="w-24 h-1.5 bg-modern-gray rounded-full overflow-hidden">
                        <motion.div
                          className="h-full rounded-full bg-gradient-to-r from-deep-blue to-primary"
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

                {/* Left column */}
                <div className="space-y-4">

                  {/* Identité */}
                  <Section title="Identité" icon={User}>
                    <div className="grid grid-cols-2 gap-3">
                      <InfoPair label="Nom d'utilisateur" value={client.username} />
                      <InfoPair label="Email" value={client.email} />
                      <InfoPair
                        label="Date de naissance"
                        value={profile?.date_naissance ?? '—'}
                      />
                      <InfoPair
                        label="Membre depuis"
                        value={client.date_joined ? formatDateFR(client.date_joined) : '—'}
                      />
                    </div>
                  </Section>

                  {/* Situation */}
                  <Section title="Situation" icon={Briefcase}>
                    <div className="grid grid-cols-2 gap-3">
                      <InfoPair
                        label="Situation familiale"
                        value={profile?.situation_familiale ? translateSituationFamiliale(profile.situation_familiale) : '—'}
                      />
                      <InfoPair
                        label="Situation professionnelle"
                        value={profile?.situation_pro ? translateSituationPro(profile.situation_pro) : '—'}
                      />
                      <InfoPair
                        label="Nombre d'enfants"
                        value={profile?.nb_enfants?.toString() ?? '—'}
                      />
                      <InfoPair
                        label="Revenus nets mensuels"
                        value={
                          profile?.revenus_net
                            ? formatDT(typeof profile.revenus_net === 'string' ? parseFloat(profile.revenus_net) : profile.revenus_net)
                            : '—'
                        }
                      />
                    </div>
                  </Section>

                  {/* Profil financier */}
                  {profile ? (
                    <>
                    <Section title="Profil Financier" icon={TrendingUp}>
                      <div className="grid grid-cols-2 gap-3">
                        <InfoPair
                          label="Capacité d'épargne"
                          value={profile.capacite_epargne ? formatDT(profile.capacite_epargne) : '—'}
                        />
                        <InfoPair
                          label="Charges mensuelles"
                          value={profile.charges_mensuelles ? formatDT(profile.charges_mensuelles) : '—'}
                        />
                        <div className="col-span-2">
                          <p className="text-xs text-gray-500 mb-1">Tolérance au risque</p>
                          {profile.tolerance_risque ? (
                            <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium ${riskColor[profile.tolerance_risque]}`}>
                              {translateToleranceRisque(profile.tolerance_risque)}
                            </span>
                          ) : <p className="text-sm text-gray-400">—</p>}
                        </div>
                      </div>

                      {profile.produits_detenus?.length > 0 && (
                        <div>
                          <p className="text-xs text-gray-500 mb-1.5">Produits détenus</p>
                          <div className="flex flex-wrap gap-1.5">
                            {profile.produits_detenus.map((p) => (
                              <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-blue-50 text-blue-700 capitalize">
                                {p.replace(/_/g, ' ')}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {profile.projets?.length > 0 && (
                        <div>
                          <p className="text-xs text-gray-500 mb-1.5">Projets</p>
                          <div className="flex flex-wrap gap-1.5">
                            {profile.projets.map((p) => (
                              <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-purple-50 text-purple-700 capitalize">
                                {p.replace(/_/g, ' ')}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {profile.priorites?.length > 0 && (
                        <div>
                          <p className="text-xs text-gray-500 mb-1.5 flex items-center gap-1">
                            <Target size={11} /> Priorités du client
                          </p>
                          <div className="flex flex-wrap gap-1.5">
                            {profile.priorites.map((p) => (
                              <span key={p} className="px-2 py-0.5 rounded-full text-xs font-medium bg-amber-50 text-amber-700 capitalize">
                                {p.replace(/_/g, ' ')}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </Section>

                    {/* Commercial engagement snapshot */}
                    {engagement && engagement.total > 0 && (
                      <Section title="Engagement commercial" icon={Target}>
                        <div className="grid grid-cols-4 gap-2 text-center">
                          <div className="p-2 rounded-lg bg-surface">
                            <p className="text-xs text-gray-500">Total</p>
                            <p className="text-lg font-bold text-deep-blue">{engagement.total}</p>
                          </div>
                          <div className="p-2 rounded-lg bg-emerald-50">
                            <p className="text-xs text-emerald-700">Acceptées</p>
                            <p className="text-lg font-bold text-emerald-700">{engagement.accepted}</p>
                          </div>
                          <div className="p-2 rounded-lg bg-red-50">
                            <p className="text-xs text-primary">Refusées</p>
                            <p className="text-lg font-bold text-primary">{engagement.rejected}</p>
                          </div>
                          <div className="p-2 rounded-lg bg-amber-50">
                            <p className="text-xs text-amber-700">En attente</p>
                            <p className="text-lg font-bold text-amber-700">{engagement.pending}</p>
                          </div>
                        </div>
                        {engagement.acceptance_rate !== null && (
                          <div className="mt-3 pt-3 border-t border-modern-gray">
                            <div className="flex items-center justify-between text-xs">
                              <span className="text-gray-500">Taux d'acceptation</span>
                              <span className={`font-bold ${
                                engagement.acceptance_rate >= 70 ? 'text-emerald-600'
                                : engagement.acceptance_rate < 30 ? 'text-primary'
                                : 'text-amber-600'
                              }`}>
                                {engagement.acceptance_rate}%
                              </span>
                            </div>
                            <div className="mt-1 h-1.5 bg-modern-gray rounded-full overflow-hidden">
                              <motion.div
                                className={`h-full rounded-full ${
                                  engagement.acceptance_rate >= 70 ? 'bg-emerald-500'
                                  : engagement.acceptance_rate < 30 ? 'bg-primary'
                                  : 'bg-amber-500'
                                }`}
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
                      Le client n'a pas encore complété son profil financier.
                    </div>
                  )}
                </div>

                {/* Right column — Recommandations */}
                <div>
                  <Section title="Top Recommandations ML" icon={Star}>
                    {recos.length === 0 ? (
                      <div className="py-6 text-center">
                        <Star size={32} className="text-modern-gray mx-auto mb-2" />
                        <p className="text-sm text-gray-400">
                          Le client n'a pas encore complété le questionnaire.
                        </p>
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
                                <ProductTypeIcon
                                  type={reco.product.type as any}
                                  size="sm"
                                />
                                <p className="text-sm font-semibold text-deep-blue leading-snug">
                                  {reco.product.nom}
                                </p>
                              </div>
                              <StatusBadge status={reco.statut} />
                            </div>

                            <div>
                              <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
                                <span>Score</span>
                                <span className="font-bold text-gold">
                                  {Math.round(reco.score_relevance * 100)}%
                                </span>
                              </div>
                              <ScoreBar score={reco.score_relevance} />
                            </div>

                            <p className="text-xs text-gray-500 line-clamp-2 italic">
                              {reco.justification}
                            </p>
                          </motion.div>
                        ))}
                      </div>
                    )}
                  </Section>
                </div>
              </div>

              {/* ----------------------------------------------------------
                  Full recommendation history (chronological)
                 ---------------------------------------------------------- */}
              {history.length > 0 && (
                <Section title={`Historique des recommandations (${history.length})`} icon={History}>
                  <div className="overflow-x-auto -mx-2 px-2">
                    <table className="w-full text-sm">
                      <thead>
                        <tr className="text-xs text-gray-500 uppercase tracking-wide border-b border-modern-gray">
                          <th className="text-left py-2 pr-3">Date</th>
                          <th className="text-left py-2 pr-3">Produit</th>
                          <th className="text-left py-2 pr-3">Type</th>
                          <th className="text-right py-2 pr-3">Score</th>
                          <th className="text-left py-2 pr-3">Statut</th>
                          <th className="text-left py-2">Justification</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-modern-gray">
                        {history.map((reco) => (
                          <tr key={reco.id} className="hover:bg-surface transition-colors">
                            <td className="py-2 pr-3 text-xs text-gray-500 whitespace-nowrap">
                              {formatDateFR(reco.date_generation)}
                            </td>
                            <td className="py-2 pr-3 font-medium text-deep-blue">
                              <div className="flex items-center gap-2">
                                <ProductTypeIcon type={reco.product.type as any} size="sm" />
                                <span>{reco.product.nom}</span>
                              </div>
                            </td>
                            <td className="py-2 pr-3 text-xs text-gray-500 capitalize">
                              {reco.product.type}
                            </td>
                            <td className="py-2 pr-3 text-right font-bold text-gold">
                              {Math.round(reco.score_relevance * 100)}%
                            </td>
                            <td className="py-2 pr-3">
                              <StatusBadge status={reco.statut} />
                            </td>
                            <td className="py-2 text-xs text-gray-500 italic max-w-md">
                              <span className="line-clamp-2">{reco.justification}</span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </Section>
              )}

            </motion.div>
          ) : null}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
