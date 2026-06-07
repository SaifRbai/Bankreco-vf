import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { User, Edit2, X, Check, ClipboardList } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { useAuthStore } from '../../store/authStore'
import { profileApi } from '../../api/profile'
import {
  formatDT,
  translateSituationFamiliale,
  translateSituationPro,
  translateToleranceRisque,
  translateProductType,
} from '../../utils/format'

interface ProfileData {
  date_naissance: string | null
  situation_familiale: string
  situation_pro: string
  nb_enfants: number
  revenus_net: number
  capacite_epargne: number
  charges_mensuelles: number
  tolerance_risque: 'low' | 'medium' | 'high'
  produits_detenus: string[]
  projets: string[]
  priorites: string[]
  segment: number | null
  segment_label: string | null
  completion_pct: number
}

const editSchema = z.object({
  capacite_epargne: z.coerce.number().min(0),
  charges_mensuelles: z.coerce.number().min(0),
  tolerance_risque: z.enum(['low', 'medium', 'high']),
})
type EditData = z.infer<typeof editSchema>

const riskColors: Record<string, string> = {
  low: 'bg-green-100 text-green-700',
  medium: 'bg-amber-100 text-amber-700',
  high: 'bg-red-100 text-primary',
}

function CompletionGauge({ pct }: { pct: number }) {
  const { t } = useTranslation()
  const radius = 40
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (pct / 100) * circumference
  return (
    <div className="flex flex-col items-center">
      <svg width="100" height="100" className="-rotate-90">
        <circle cx="50" cy="50" r={radius} fill="none" stroke="#E5E7EB" strokeWidth="10" />
        <motion.circle
          cx="50" cy="50" r={radius}
          fill="none"
          stroke="#1E3A5F"
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.2, ease: 'easeOut' }}
        />
      </svg>
      <p className="text-xl font-bold text-deep-blue -mt-1">{pct}%</p>
      <p className="text-xs text-gray-500">{t('common.completed')}</p>
    </div>
  )
}

export default function ProfilePage() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const user = useAuthStore((s) => s.user)
  const { t } = useTranslation()

  const [profile, setProfile] = useState<ProfileData | null>(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [saving, setSaving] = useState(false)

  const { register, handleSubmit, reset, formState: { errors } } = useForm<EditData>({
    resolver: zodResolver(editSchema),
  })

  async function fetchProfile() {
    setLoading(true)
    try {
      const res = await profileApi.getMe()
      setProfile(res.data)
      reset({
        capacite_epargne: res.data.capacite_epargne,
        charges_mensuelles: res.data.charges_mensuelles,
        tolerance_risque: res.data.tolerance_risque,
      })
    } catch {
      push(t('profile_page.error_load'), 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchProfile() }, [])

  async function onSave(data: EditData) {
    setSaving(true)
    try {
      const res = await profileApi.updateMe(data as Record<string, unknown>)
      setProfile((prev) => prev ? { ...prev, ...res.data } : res.data)
      setEditing(false)
      push(t('profile_page.toast_saved'), 'success')
    } catch {
      push(t('profile_page.toast_save_err'), 'error')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <SidebarLayout>
        <div className="max-w-3xl mx-auto py-6 space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="bg-white rounded-2xl p-6 shadow animate-pulse">
              <div className="h-5 bg-gray-200 rounded w-1/3 mb-4" />
              <div className="space-y-2">
                <div className="h-4 bg-gray-100 rounded w-full" />
                <div className="h-4 bg-gray-100 rounded w-2/3" />
              </div>
            </div>
          ))}
        </div>
      </SidebarLayout>
    )
  }

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="max-w-3xl mx-auto py-6 space-y-5 pb-10">

          {/* Header card */}
          <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-6">
            <div className="flex items-center gap-6">
              <CompletionGauge pct={profile?.completion_pct ?? 0} />
              <div className="flex-1 min-w-0">
                <h1 className="text-xl font-bold text-deep-blue truncate">{user?.username}</h1>
                {profile?.segment_label ? (
                  <span className="inline-flex items-center mt-1 px-3 py-1 rounded-full text-sm font-semibold bg-deep-blue text-white">
                    {profile.segment_label}
                  </span>
                ) : (
                  <span className="text-sm text-gray-400">{t('profile_page.segment_none')}</span>
                )}
                <p className="text-xs text-gray-500 mt-2">
                  {profile?.completion_pct === 100
                    ? t('profile_page.profile_complete')
                    : t('profile_page.profile_incomplete')}
                </p>
                {(profile?.completion_pct ?? 0) < 100 && (
                  <button
                    onClick={() => navigate('/client/questionnaire')}
                    className="mt-2 text-xs font-semibold text-primary hover:underline flex items-center gap-1"
                  >
                    <ClipboardList size={12} /> {t('profile_page.btn_questionnaire')}
                  </button>
                )}
              </div>
            </div>
          </div>

          {/* Section 1 — Informations personnelles */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
            <div className="flex items-center gap-2 mb-4">
              <User size={16} className="text-deep-blue" />
              <h2 className="text-base font-bold text-deep-blue">{t('profile_page.section_personal')}</h2>
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <InfoRow label={t('profile_page.username')} value={user?.username} />
              <InfoRow label={t('profile_page.dob')} value={profile?.date_naissance ?? '—'} />
              <InfoRow label={t('profile_page.family_status')} value={profile?.situation_familiale ? translateSituationFamiliale(profile.situation_familiale) : '—'} />
              <InfoRow label={t('profile_page.job_status')} value={profile?.situation_pro ? translateSituationPro(profile.situation_pro) : '—'} />
              <InfoRow label={t('profile_page.children')} value={profile?.nb_enfants?.toString() ?? '0'} />
              <InfoRow label={t('profile_page.income')} value={profile?.revenus_net ? formatDT(profile.revenus_net) : '—'} />
            </div>
          </div>

          {/* Section 2 — Profil financier (éditable) */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <h2 className="text-base font-bold text-deep-blue">{t('profile_page.section_financial')}</h2>
              </div>
              {!editing && (
                <button
                  onClick={() => setEditing(true)}
                  className="flex items-center gap-1.5 text-xs font-semibold text-deep-blue border border-deep-blue px-3 py-1.5 rounded-lg hover:bg-deep-blue hover:text-white transition-colors"
                >
                  <Edit2 size={12} /> {t('profile_page.btn_edit')}
                </button>
              )}
            </div>

            <AnimatePresence mode="wait">
              {editing ? (
                <motion.form
                  key="edit"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  onSubmit={handleSubmit(onSave)}
                  className="space-y-4"
                >
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="form-label">{t('profile_page.field_savings')}</label>
                      <input type="number" min={0} {...register('capacite_epargne')} className="form-input" />
                      {errors.capacite_epargne && <p className="form-error">{errors.capacite_epargne.message}</p>}
                    </div>
                    <div>
                      <label className="form-label">{t('profile_page.field_charges')}</label>
                      <input type="number" min={0} {...register('charges_mensuelles')} className="form-input" />
                      {errors.charges_mensuelles && <p className="form-error">{errors.charges_mensuelles.message}</p>}
                    </div>
                  </div>
                  <div>
                    <label className="form-label">{t('profile_page.field_risk')}</label>
                    <select {...register('tolerance_risque')} className="form-input">
                      <option value="low">{t('profile_page.risk_low')}</option>
                      <option value="medium">{t('profile_page.risk_medium')}</option>
                      <option value="high">{t('profile_page.risk_high')}</option>
                    </select>
                  </div>
                  <div className="flex gap-3 pt-2">
                    <button
                      type="button"
                      onClick={() => { setEditing(false); reset() }}
                      className="flex items-center gap-1 px-4 py-2 rounded-xl border border-modern-gray text-gray-600 hover:bg-surface text-sm"
                    >
                      <X size={14} /> {t('profile_page.btn_cancel')}
                    </button>
                    <button
                      type="submit"
                      disabled={saving}
                      className="flex items-center gap-1 btn-primary px-5 py-2 text-sm disabled:opacity-60"
                    >
                      <Check size={14} /> {saving ? t('common.loading') : t('profile_page.btn_save')}
                    </button>
                  </div>
                </motion.form>
              ) : (
                <motion.div key="view" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <InfoRow label={t('profile_page.savings_label')} value={profile?.capacite_epargne ? formatDT(profile.capacite_epargne) : '—'} />
                    <InfoRow label={t('profile_page.charges_label')} value={profile?.charges_mensuelles ? formatDT(profile.charges_mensuelles) : '—'} />
                    <div>
                      <p className="text-xs text-gray-500 mb-1">{t('profile_page.field_risk')}</p>
                      {profile?.tolerance_risque ? (
                        <span className={`inline-flex px-2.5 py-0.5 rounded-full text-xs font-medium ${riskColors[profile.tolerance_risque]}`}>
                          {translateToleranceRisque(profile.tolerance_risque)}
                        </span>
                      ) : <p className="font-medium text-elegant-black">—</p>}
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Section 3 — Préférences */}
          <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-bold text-deep-blue">{t('profile_page.section_prefs')}</h2>
              <button
                onClick={() => navigate('/client/questionnaire')}
                className="flex items-center gap-1.5 text-xs font-semibold text-gray-500 hover:text-deep-blue"
              >
                <ClipboardList size={13} /> {t('profile_page.btn_update_questionnaire')}
              </button>
            </div>
            <div className="space-y-4">
              <div>
                <p className="text-xs text-gray-500 mb-2">{t('profile_page.products_held')}</p>
                <div className="flex flex-wrap gap-2">
                  {profile?.produits_detenus?.length ? (
                    profile.produits_detenus.map((p) => (
                      <span key={p} className="px-2.5 py-1 rounded-full text-xs font-medium bg-blue-50 text-blue-700">
                        {translateProductType(p) || p}
                      </span>
                    ))
                  ) : <span className="text-sm text-gray-400">{t('common.none')}</span>}
                </div>
              </div>
              <div>
                <p className="text-xs text-gray-500 mb-2">{t('profile_page.projects')}</p>
                <div className="flex flex-wrap gap-2">
                  {profile?.projets?.length ? (
                    profile.projets.map((p) => (
                      <span key={p} className="px-2.5 py-1 rounded-full text-xs font-medium bg-purple-50 text-purple-700 capitalize">
                        {p.replace(/_/g, ' ')}
                      </span>
                    ))
                  ) : <span className="text-sm text-gray-400">{t('common.none')}</span>}
                </div>
              </div>
              <div>
                <p className="text-xs text-gray-500 mb-2">{t('profile_page.priorities')}</p>
                {profile?.priorites?.length ? (
                  <ol className="space-y-1">
                    {profile.priorites.map((p, i) => (
                      <li key={p} className="flex items-center gap-2 text-sm text-gray-700">
                        <span className="w-5 h-5 rounded-full bg-gold text-white text-xs flex items-center justify-center font-bold flex-shrink-0">
                          {i + 1}
                        </span>
                        <span className="capitalize">{p.replace(/_/g, ' ')}</span>
                      </li>
                    ))}
                  </ol>
                ) : <span className="text-sm text-gray-400">{t('common.none_f')}</span>}
              </div>
            </div>
          </div>

        </div>
      </PageTransition>
    </SidebarLayout>
  )
}

function InfoRow({ label, value }: { label: string; value?: string | null }) {
  return (
    <div>
      <p className="text-xs text-gray-500">{label}</p>
      <p className="font-medium text-elegant-black mt-0.5">{value || '—'}</p>
    </div>
  )
}
