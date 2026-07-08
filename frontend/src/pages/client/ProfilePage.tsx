import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { User, Edit2, X, Check, ClipboardList, Building2, Activity } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis,
  ResponsiveContainer, Tooltip,
} from 'recharts'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { useAuthStore } from '../../store/authStore'
import { profileApi } from '../../api/profile'
import { creditsApi, type Sector, type CompanyProfile } from '../../api/credits'
import { useLocalized } from '../../hooks/useLocalized'
import {
  formatDT,
  translateSituationFamiliale,
  translateSituationPro,
  translateToleranceRisque,
  translateProductType,
} from '../../utils/format'

const NEED_OPTIONS = [
  { value: 'investissement', label: 'Investissement' },
  { value: 'trésorerie', label: 'Trésorerie' },
  { value: 'équipement', label: 'Équipement' },
  { value: 'immobilier', label: 'Immobilier' },
  { value: 'export', label: 'Export' },
]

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

  // Company profile state
  const [sectors, setSectors] = useState<Sector[]>([])
  const [companyProfile, setCompanyProfile] = useState<CompanyProfile | null>(null)
  const [editingCompany, setEditingCompany] = useState(false)
  const [savingCompany, setSavingCompany] = useState(false)
  const [companyForm, setCompanyForm] = useState<Partial<CompanyProfile>>({})

  const { getLocalized } = useLocalized()

  const { register, handleSubmit, reset, formState: { errors } } = useForm<EditData>({
    resolver: zodResolver(editSchema) as any,
  })

  async function fetchProfile() {
    setLoading(true)
    try {
      const requests: Promise<unknown>[] = [profileApi.getMe()]
      if (user?.role === 'client_societe') {
        requests.push(creditsApi.getSectors(), creditsApi.getCompanyProfile())
      }
      const [profileRes, sectorsRes, companyRes] = await Promise.all(requests) as [
        Awaited<ReturnType<typeof profileApi.getMe>>,
        Awaited<ReturnType<typeof creditsApi.getSectors>> | undefined,
        Awaited<ReturnType<typeof creditsApi.getCompanyProfile>> | undefined,
      ]
      setProfile(profileRes.data)
      if (sectorsRes) setSectors(sectorsRes.data)
      if (companyRes) setCompanyProfile(companyRes.data)
      reset({
        capacite_epargne: profileRes.data.capacite_epargne,
        charges_mensuelles: profileRes.data.charges_mensuelles,
        tolerance_risque: profileRes.data.tolerance_risque,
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

  async function onSaveCompany() {
    setSavingCompany(true)
    try {
      const res = await creditsApi.updateCompanyProfile(companyForm)
      setCompanyProfile(res.data)
      setEditingCompany(false)
      push(t('company_profile.toast_saved'), 'success')
    } catch {
      push(t('company_profile.toast_error'), 'error')
    } finally {
      setSavingCompany(false)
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
                {(profile?.completion_pct ?? 0) < 100 && user?.role !== 'client_societe' && (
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
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-4">
              <div className="flex flex-col gap-1">
                <h2 className="text-base font-bold text-deep-blue">{t('profile_page.section_financial')}</h2>
                <p className="text-xs text-gray-500 font-normal">{t('profile_page.section_financial_desc')}</p>
              </div>
              {!editing && (
                <button
                  onClick={() => setEditing(true)}
                  className="flex items-center gap-1.5 text-xs font-semibold text-deep-blue border border-deep-blue px-3 py-1.5 rounded-lg hover:bg-deep-blue hover:text-white transition-colors self-start sm:self-auto shrink-0"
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
                  onSubmit={handleSubmit(onSave as any)}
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

          {/* Section 2b — Radar chart profil financier (individuel only) */}
          {user?.role !== 'client_societe' && profile && (profile.completion_pct ?? 0) > 0 && (
            <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
              <div className="flex flex-col gap-1 mb-4">
                <div className="flex items-center gap-2">
                  <Activity size={16} className="text-deep-blue" />
                  <h2 className="text-base font-bold text-deep-blue">{t('profile_radar.section_title')}</h2>
                </div>
                <p className="text-xs text-gray-500">{t('profile_radar.section_desc')}</p>
              </div>
              <ResponsiveContainer width="100%" height={260}>
                <RadarChart data={[
                  {
                    subject: t('profile_radar.axis_risk'),
                    value: profile.tolerance_risque === 'high' ? 100 : profile.tolerance_risque === 'medium' ? 66 : 33,
                  },
                  {
                    subject: t('profile_radar.axis_savings'),
                    value: Math.min(100, Math.round(
                      profile.revenus_net > 0
                        ? (profile.capacite_epargne / profile.revenus_net) * 100
                        : 0
                    )),
                  },
                  {
                    subject: t('profile_radar.axis_stability'),
                    value: Math.max(0, Math.min(100, Math.round(
                      profile.revenus_net > 0
                        ? 100 - (profile.charges_mensuelles / profile.revenus_net) * 100
                        : 0
                    ))),
                  },
                  {
                    subject: t('profile_radar.axis_completion'),
                    value: profile.completion_pct ?? 0,
                  },
                  {
                    subject: t('profile_radar.axis_diversity'),
                    value: Math.min(100, (profile.produits_detenus?.length ?? 0) * 20),
                  },
                  {
                    subject: t('profile_radar.axis_projects'),
                    value: Math.min(100, (profile.projets?.length ?? 0) * 25),
                  },
                ]}>
                  <PolarGrid stroke="#E5E7EB" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: '#6B7280', fontSize: 11 }} />
                  <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#9CA3AF', fontSize: 10 }} />
                  <Radar
                    name={t('profile_radar.section_title')}
                    dataKey="value"
                    stroke="#1E3A5F"
                    fill="#1E3A5F"
                    fillOpacity={0.18}
                    strokeWidth={2}
                  />
                  <Tooltip
                    formatter={(v: any) => [`${v}/100`]}
                    contentStyle={{ borderRadius: 8, fontSize: 12, border: '1px solid #E5E7EB' }}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Section 3 — Profil entreprise (client_societe only) */}
          {user?.role === 'client_societe' && <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Building2 size={16} className="text-deep-blue" />
                <h2 className="text-base font-bold text-deep-blue">{t('company_profile.section_title')}</h2>
              </div>
              {!editingCompany && (
                <button
                  onClick={() => {
                    setCompanyForm({
                      sector_id: companyProfile?.sector_id ?? null,
                      company_age_years: companyProfile?.company_age_years ?? null,
                      annual_revenue: companyProfile?.annual_revenue ?? null,
                      employee_count: companyProfile?.employee_count ?? null,
                      primary_need: companyProfile?.primary_need ?? null,
                    })
                    setEditingCompany(true)
                  }}
                  className="flex items-center gap-1.5 text-xs font-semibold text-deep-blue border border-deep-blue px-3 py-1.5 rounded-lg hover:bg-deep-blue hover:text-white transition-colors"
                >
                  <Edit2 size={12} /> {t('company_profile.btn_edit')}
                </button>
              )}
            </div>

            <p className="text-xs text-gray-400 mb-4">{t('company_profile.section_subtitle')}</p>

            <AnimatePresence mode="wait">
              {editingCompany ? (
                <motion.div key="edit-company" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="form-label">{t('company_profile.field_sector')}</label>
                      <select
                        value={companyForm.sector_id ?? ''}
                        onChange={e => setCompanyForm(f => ({ ...f, sector_id: e.target.value ? Number(e.target.value) : null }))}
                        className="form-input"
                      >
                        <option value="">{t('common.select_placeholder')}</option>
                        {sectors.map(s => <option key={s.id} value={s.id}>{getLocalized(s.name)}</option>)}
                      </select>
                    </div>
                    <div>
                      <label className="form-label">{t('company_profile.field_need')}</label>
                      <select
                        value={companyForm.primary_need ?? ''}
                        onChange={e => setCompanyForm(f => ({ ...f, primary_need: e.target.value || null }))}
                        className="form-input"
                      >
                        <option value="">{t('common.select_placeholder')}</option>
                        {NEED_OPTIONS.map(n => <option key={n.value} value={n.value}>{n.label}</option>)}
                      </select>
                    </div>
                    <div>
                      <label className="form-label">{t('company_profile.field_age')}</label>
                      <input
                        type="number" min={0}
                        value={companyForm.company_age_years ?? ''}
                        onChange={e => setCompanyForm(f => ({ ...f, company_age_years: e.target.value ? Number(e.target.value) : null }))}
                        className="form-input"
                      />
                    </div>
                    <div>
                      <label className="form-label">{t('company_profile.field_employees')}</label>
                      <input
                        type="number" min={0}
                        value={companyForm.employee_count ?? ''}
                        onChange={e => setCompanyForm(f => ({ ...f, employee_count: e.target.value ? Number(e.target.value) : null }))}
                        className="form-input"
                      />
                    </div>
                    <div className="col-span-2">
                      <label className="form-label">{t('company_profile.field_revenue')}</label>
                      <input
                        type="number" min={0}
                        value={companyForm.annual_revenue ?? ''}
                        onChange={e => setCompanyForm(f => ({ ...f, annual_revenue: e.target.value ? Number(e.target.value) : null }))}
                        className="form-input"
                      />
                    </div>
                  </div>
                  <div className="flex gap-3 pt-2">
                    <button
                      type="button"
                      onClick={() => setEditingCompany(false)}
                      className="flex items-center gap-1 px-4 py-2 rounded-xl border border-modern-gray text-gray-600 hover:bg-surface text-sm"
                    >
                      <X size={14} /> {t('company_profile.btn_cancel')}
                    </button>
                    <button
                      type="button"
                      onClick={onSaveCompany}
                      disabled={savingCompany}
                      className="flex items-center gap-1 btn-primary px-5 py-2 text-sm disabled:opacity-60"
                    >
                      <Check size={14} /> {savingCompany ? t('common.loading') : t('company_profile.btn_save')}
                    </button>
                  </div>
                </motion.div>
              ) : (
                <motion.div key="view-company" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <InfoRow label={t('company_profile.field_sector')} value={companyProfile?.sector_name ?? t('company_profile.not_set')} />
                    <InfoRow label={t('company_profile.field_need')} value={companyProfile?.primary_need ? NEED_OPTIONS.find(n => n.value === companyProfile.primary_need)?.label : t('company_profile.not_set')} />
                    <InfoRow label={t('company_profile.field_age')} value={companyProfile?.company_age_years != null ? `${companyProfile.company_age_years} ${t('company_profile.years')}` : t('company_profile.not_set')} />
                    <InfoRow label={t('company_profile.field_employees')} value={companyProfile?.employee_count != null ? `${companyProfile.employee_count} ${t('company_profile.employees')}` : t('company_profile.not_set')} />
                    <InfoRow label={t('company_profile.field_revenue')} value={companyProfile?.annual_revenue != null ? `${Number(companyProfile.annual_revenue).toLocaleString('fr-TN')} TND` : t('company_profile.not_set')} />
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>}

          {/* Section 4 — Préférences (individuel only) */}
          {user?.role !== 'client_societe' && <div className="bg-white rounded-2xl shadow border border-modern-gray p-6">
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
          </div>}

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
