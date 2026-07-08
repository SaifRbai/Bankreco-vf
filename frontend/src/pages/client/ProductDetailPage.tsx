import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowLeft, Percent, FileText, Users, CheckCircle, XCircle } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ProductTypeIcon from '../../components/ProductTypeIcon'
import ScoreBar from '../../components/ScoreBar'
import StatusBadge from '../../components/StatusBadge'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { productsApi } from '../../api/products'
import { recommendationsApi } from '../../api/recommendations'
import { translateProductType, formatRelativeDate } from '../../utils/format'
import { useLocalized } from '../../hooks/useLocalized'

interface BankProduct {
  id: number
  nom: string | Record<string, string>
  type: 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'
  taux_interet: string | null
  conditions: string | Record<string, string>
  cible_profil: string | Record<string, string>
  description: string | Record<string, string>
  is_active: boolean
  created_at: string
}

interface RecommendationData {
  id: number
  product: { id: number; nom: string | Record<string, string>; type: string }
  score_relevance: number
  justification: string
  statut: 'pending' | 'accepted' | 'rejected'
  date_generation: string
}

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t } = useTranslation()
  const { getLocalized } = useLocalized()

  const [product, setProduct] = useState<BankProduct | null>(null)
  const [reco, setReco] = useState<RecommendationData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [confirmReject, setConfirmReject] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  async function fetchData() {
    if (!id) return
    setLoading(true)
    setError('')
    try {
      const [productRes, recosRes] = await Promise.all([
        productsApi.detail(Number(id)),
        recommendationsApi.list(),
      ])
      setProduct(productRes.data)
      const allRecos: RecommendationData[] = recosRes.data.results ?? recosRes.data
      const matched = allRecos.find((r) => r.product.id === Number(id)) ?? null
      setReco(matched)
    } catch {
      setError(t('product_detail.error_load'))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [id])

  async function handleFeedback(action: 'accept' | 'reject') {
    if (!reco || submitting) return
    setSubmitting(true)
    try {
      await recommendationsApi.feedback(reco.id, action)
      setReco((prev) => prev ? { ...prev, statut: action === 'accept' ? 'accepted' : 'rejected' } : prev)
      push(action === 'accept' ? t('client_dashboard.toast_accepted') : t('client_dashboard.toast_rejected'), action === 'accept' ? 'success' : 'info')
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status
      if (status === 409) {
        setReco((prev) => prev ? { ...prev, statut: action === 'accept' ? 'accepted' : 'rejected' } : prev)
        push(t('client_dashboard.toast_already_processed', 'Cette recommandation a déjà été traitée.'), 'info')
      } else {
        push(t('client_dashboard.toast_error'), 'error')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <SidebarLayout>
      <PageTransition>
        <ConfirmDialog
          open={confirmReject}
          title={t('product_detail.confirm_reject_title')}
          message={t('product_detail.confirm_reject_msg')}
          onConfirm={() => { handleFeedback('reject'); setConfirmReject(false) }}
          onCancel={() => setConfirmReject(false)}
        />

        <div className="max-w-2xl mx-auto py-6 pb-10">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-deep-blue mb-5 transition-colors"
          >
            <ArrowLeft size={16} /> {t('product_detail.btn_back')}
          </button>

          {loading ? (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <div key={i} className="bg-white rounded-2xl p-6 shadow animate-pulse">
                  <div className="h-5 bg-gray-200 rounded w-1/3 mb-4" />
                  <div className="space-y-2">
                    <div className="h-4 bg-gray-100 rounded w-full" />
                    <div className="h-4 bg-gray-100 rounded w-3/4" />
                  </div>
                </div>
              ))}
            </div>
          ) : error ? (
            <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
              <p className="text-primary font-medium mb-3">{error}</p>
              <button onClick={fetchData} className="btn-primary px-4 py-2 text-sm">{t('product_detail.btn_retry')}</button>
            </div>
          ) : product ? (
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-4"
            >
              {/* Header */}
              <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-6">
                <div className="flex items-start gap-4">
                  <ProductTypeIcon type={product.type} size="lg" />
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h1 className="text-xl font-bold text-deep-blue">{getLocalized(product.nom)}</h1>
                      {!product.is_active && (
                        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-500">
                          {t('product_detail.status_inactive')}
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700">
                        {translateProductType(product.type)}
                      </span>
                    </div>
                    {product.taux_interet && (
                      <div className="flex items-center gap-2 mt-3">
                        <Percent size={18} className="text-gold" />
                        <span className="text-2xl font-bold text-gold">{product.taux_interet}%</span>
                        <span className="text-sm text-gray-500">{t('product_detail.interest_rate')}</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>

              {/* Description */}
              <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
                <div className="flex items-center gap-2 mb-3">
                  <FileText size={16} className="text-deep-blue" />
                  <h2 className="text-base font-bold text-deep-blue">{t('product_detail.description')}</h2>
                </div>
                <p className="text-sm text-gray-600 leading-relaxed">{getLocalized(product.description)}</p>
              </div>

              {/* Conditions */}
              {getLocalized(product.conditions) && (
                <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
                  <div className="flex items-center gap-2 mb-3">
                    <FileText size={16} className="text-deep-blue" />
                    <h2 className="text-base font-bold text-deep-blue">{t('product_detail.conditions')}</h2>
                  </div>
                  <p className="text-sm text-gray-600 leading-relaxed">{getLocalized(product.conditions)}</p>
                </div>
              )}

              {/* Cible profil */}
              {getLocalized(product.cible_profil) && (
                <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
                  <div className="flex items-center gap-2 mb-3">
                    <Users size={16} className="text-deep-blue" />
                    <h2 className="text-base font-bold text-deep-blue">{t('product_detail.target_profile')}</h2>
                  </div>
                  <p className="text-sm text-gray-600">{getLocalized(product.cible_profil)}</p>
                </div>
              )}

              {/* Recommandation */}
              {reco && (
                <div className="bg-gradient-to-br from-deep-blue/5 to-primary/5 rounded-2xl border border-deep-blue/20 p-6">
                  <h2 className="text-base font-bold text-deep-blue mb-4">{t('product_detail.your_reco')}</h2>
                  <div className="space-y-3">
                    <div>
                      <div className="flex items-center justify-between text-sm mb-1.5">
                        <span className="text-gray-600">{t('product_detail.relevance_score')}</span>
                        <span className="font-bold text-gold">{Math.round(reco.score_relevance * 100)}%</span>
                      </div>
                      <ScoreBar score={reco.score_relevance} showLabel={false} />
                    </div>

                    <p className="text-sm text-gray-600 italic bg-white/60 rounded-xl p-3">
                      "{reco.justification}"
                    </p>

                    <div className="flex items-center justify-between text-xs text-gray-500">
                      <span>Générée {formatRelativeDate(reco.date_generation)}</span>
                      <StatusBadge status={reco.statut} />
                    </div>

                    {reco.statut === 'pending' && (
                      <div className="flex gap-3 pt-2 border-t border-deep-blue/10">
                        <button
                          onClick={() => handleFeedback('accept')}
                          disabled={submitting}
                          className="flex-1 flex items-center justify-center gap-2 bg-green-600 hover:bg-green-700 text-white text-sm font-semibold py-2.5 rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          <CheckCircle size={16} /> {t('product_detail.btn_accept')}
                        </button>
                        <button
                          onClick={() => setConfirmReject(true)}
                          disabled={submitting}
                          className="flex-1 flex items-center justify-center gap-2 bg-primary hover:bg-primary-dark text-white text-sm font-semibold py-2.5 rounded-xl transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                        >
                          <XCircle size={16} /> {t('product_detail.btn_reject')}
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              )}

            </motion.div>
          ) : null}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
