import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion } from 'framer-motion'
import { Shield, TrendingUp, Zap, CheckCircle, LayoutDashboard } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import ScoreBar from '../../components/ScoreBar'
import StepWizard, { type WizardStep } from '../../components/StepWizard'
import { useToastStore } from '../../components/Toast'
import { profileApi } from '../../api/profile'
import { useLocalized } from '../../hooks/useLocalized'

const schema = z.object({
  date_naissance: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'Date invalide'),
  situation_familiale: z.enum(['single', 'married', 'divorced', 'widowed']),
  situation_pro: z.enum(['employed', 'self_employed', 'unemployed', 'retired', 'student']),
  nb_enfants: z.coerce.number().min(0).max(15),
  revenus_net: z.coerce.number().positive('Doit être positif'),
  capacite_epargne: z.coerce.number().min(0),
  charges_mensuelles: z.coerce.number().min(0),
  tolerance_risque: z.enum(['low', 'medium', 'high']),
  produits_detenus: z.array(z.string()),
  projets: z.array(z.string()),
  priorites: z.array(z.string()),
})

type FormData = z.infer<typeof schema>

const STEP_FIELDS: (keyof FormData)[][] = [
  ['date_naissance', 'situation_familiale', 'situation_pro', 'nb_enfants'],
  ['revenus_net', 'capacite_epargne', 'charges_mensuelles'],
  ['tolerance_risque', 'produits_detenus'],
  ['projets', 'priorites'],
]

interface RecoResult {
  id: number
  product: { nom: string | Record<string, string>; type: string }
  score_relevance: number
  justification: string
}

interface SubmitResult {
  segment: { label: string } | null
  recommendations: RecoResult[]
}

export default function QuestionnairePage() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t } = useTranslation()
  const { getLocalized } = useLocalized()
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState<SubmitResult | null>(null)

  const { register, handleSubmit, trigger, watch, setValue, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema) as any,
    defaultValues: {
      produits_detenus: [],
      projets: [],
      priorites: [],
    },
  })

  useEffect(() => {
    async function fetchProfile() {
      try {
        const res = await profileApi.getMe()
        if (res.data) {
          reset({
            date_naissance: res.data.date_naissance ?? undefined,
            situation_familiale: res.data.situation_familiale ?? undefined,
            situation_pro: res.data.situation_pro ?? undefined,
            nb_enfants: res.data.nb_enfants ?? undefined,
            revenus_net: res.data.revenus_net ?? undefined,
            capacite_epargne: res.data.capacite_epargne ?? undefined,
            charges_mensuelles: res.data.charges_mensuelles ?? undefined,
            tolerance_risque: res.data.tolerance_risque ?? undefined,
            produits_detenus: res.data.produits_detenus ?? [],
            projets: res.data.projets ?? [],
            priorites: res.data.priorites ?? [],
          })
        }
      } catch (err) {
        console.error("Failed to load profile:", err)
      }
    }
    fetchProfile()
  }, [reset])

  const tolerance = watch('tolerance_risque')
  const projetsValue = watch('projets') ?? []
  const prioritesValue = watch('priorites') ?? []

  function toggleArray(field: 'produits_detenus' | 'projets' | 'priorites', value: string) {
    const current: string[] = watch(field) ?? []
    const next = current.includes(value) ? current.filter((v) => v !== value) : [...current, value]
    setValue(field, next)
  }

  async function onSubmit(data: FormData) {
    setSubmitting(true)
    try {
      const res = await profileApi.submitQuestionnaire(data as Record<string, unknown>)
      setResult(res.data)
    } catch {
      push(t('questionnaire.error_submit'), 'error')
    } finally {
      setSubmitting(false)
    }
  }

  const PRODUITS_OPTIONS = [
    { value: 'livret_a', label: t('questionnaire.product_livret') },
    { value: 'pel', label: t('questionnaire.product_pel') },
    { value: 'assurance_vie', label: t('questionnaire.product_assurance') },
    { value: 'actions', label: t('questionnaire.product_actions') },
    { value: 'obligations', label: t('questionnaire.product_obligations') },
    { value: 'immobilier', label: t('questionnaire.product_immobilier') },
  ]

  const PROJETS_OPTIONS = [
    { value: 'achat_immobilier', label: t('questionnaire.project_real_estate') },
    { value: 'retraite', label: t('questionnaire.project_retirement') },
    { value: 'voyage', label: t('questionnaire.project_travel') },
    { value: 'etudes', label: t('questionnaire.project_studies') },
    { value: 'investissement', label: t('questionnaire.project_investment') },
  ]

  const PRIORITES_OPTIONS = [
    { value: 'securite', label: t('questionnaire.priority_security') },
    { value: 'rendement', label: t('questionnaire.priority_return') },
    { value: 'liquidite', label: t('questionnaire.priority_liquidity') },
    { value: 'diversification', label: t('questionnaire.priority_diversification') },
  ]

  const STEP_TITLES = [
    t('questionnaire.step_personal'),
    t('questionnaire.step_financial'),
    t('questionnaire.step_risk'),
    t('questionnaire.step_projects'),
  ]

  if (result) {
    return (
      <SidebarLayout>
        <div className="max-w-2xl mx-auto py-8">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-2xl shadow-2xl p-8 text-center space-y-6"
          >
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto">
              <CheckCircle size={36} className="text-green-600" />
            </div>
            <h2 className="text-2xl font-bold text-deep-blue">{t('questionnaire.success_title')}</h2>
            {result.segment && (
              <div>
                <p className="text-sm text-gray-500 mb-2">{t('questionnaire.your_segment')}</p>
                <span className="inline-flex items-center px-5 py-2 rounded-xl text-lg font-bold bg-gradient-to-r from-deep-blue to-primary text-white">
                  {result.segment.label}
                </span>
              </div>
            )}
            {result.recommendations?.length > 0 && (
              <div className="text-left space-y-3">
                <p className="text-sm font-semibold text-gray-600">{t('questionnaire.your_recos')}</p>
                {result.recommendations.slice(0, 5).map((r) => (
                  <div key={r.id} className="bg-surface rounded-xl p-4 space-y-2">
                    <div className="flex items-center justify-between">
                      <p className="font-semibold text-deep-blue text-sm">{getLocalized(r.product.nom)}</p>
                      <span className="text-xs font-bold text-gold">{Math.round(r.score_relevance * 100)}%</span>
                    </div>
                    <ScoreBar score={r.score_relevance} />
                    <p className="text-xs text-gray-500 line-clamp-2">{r.justification}</p>
                  </div>
                ))}
              </div>
            )}
            <button
              onClick={() => navigate('/client/dashboard')}
              className="btn-primary w-full py-3 flex items-center justify-center gap-2"
            >
              <LayoutDashboard size={18} /> {t('questionnaire.btn_go_dashboard')}
            </button>
          </motion.div>
        </div>
      </SidebarLayout>
    )
  }

  const steps: WizardStep[] = [
    {
      title: STEP_TITLES[0],
      content: (
        <div className="space-y-4">
          <div>
            <label className="form-label">{t('questionnaire.field_dob')}</label>
            <input type="date" {...register('date_naissance')} className="form-input" />
            {errors.date_naissance && <p className="form-error">{errors.date_naissance.message}</p>}
          </div>
          <div>
            <label className="form-label">{t('questionnaire.field_family')}</label>
            <select {...register('situation_familiale')} className="form-input">
              <option value="">{t('common.select_placeholder')}</option>
              <option value="single">{t('family_status.single')}</option>
              <option value="married">{t('family_status.married')}</option>
              <option value="divorced">{t('family_status.divorced')}</option>
              <option value="widowed">{t('family_status.widowed')}</option>
            </select>
            {errors.situation_familiale && <p className="form-error">{t('common.required')}</p>}
          </div>
          <div>
            <label className="form-label">{t('questionnaire.field_job')}</label>
            <select {...register('situation_pro')} className="form-input">
              <option value="">{t('common.select_placeholder')}</option>
              <option value="employed">{t('job_status.employed')}</option>
              <option value="self_employed">{t('job_status.self_employed')}</option>
              <option value="unemployed">{t('job_status.unemployed')}</option>
              <option value="retired">{t('job_status.retired')}</option>
              <option value="student">{t('job_status.student')}</option>
            </select>
            {errors.situation_pro && <p className="form-error">{t('common.required')}</p>}
          </div>
          <div>
            <label className="form-label">{t('questionnaire.field_children')}</label>
            <input type="number" min={0} max={15} {...register('nb_enfants')} className="form-input" placeholder="0" />
            {errors.nb_enfants && <p className="form-error">{errors.nb_enfants.message}</p>}
          </div>
        </div>
      ),
    },
    {
      title: STEP_TITLES[1],
      content: (
        <div className="space-y-4">
          <div>
            <label className="form-label">{t('questionnaire.field_income')}</label>
            <input type="number" min={0} {...register('revenus_net')} className="form-input" placeholder={t('questionnaire.field_income_ph')} />
            {errors.revenus_net && <p className="form-error">{errors.revenus_net.message}</p>}
          </div>
          <div>
            <label className="form-label">{t('questionnaire.field_savings')}</label>
            <input type="number" min={0} {...register('capacite_epargne')} className="form-input" placeholder={t('questionnaire.field_savings_ph')} />
            {errors.capacite_epargne && <p className="form-error">{errors.capacite_epargne.message}</p>}
          </div>
          <div>
            <label className="form-label">{t('questionnaire.field_charges')}</label>
            <input type="number" min={0} {...register('charges_mensuelles')} className="form-input" placeholder="ex: 30000" />
            {errors.charges_mensuelles && <p className="form-error">{errors.charges_mensuelles.message}</p>}
          </div>
        </div>
      ),
    },
    {
      title: STEP_TITLES[2],
      content: (
        <div className="space-y-6">
          <div>
            <label className="form-label mb-3 block">{t('questionnaire.field_risk')}</label>
            <div className="grid grid-cols-3 gap-3">
              {[
                { value: 'low', icon: Shield, label: t('questionnaire.risk_low'), desc: t('questionnaire.risk_low_desc'), color: 'border-green-400 bg-green-50 text-green-700' },
                { value: 'medium', icon: TrendingUp, label: t('questionnaire.risk_medium'), desc: t('questionnaire.risk_medium_desc'), color: 'border-amber-400 bg-amber-50 text-amber-700' },
                { value: 'high', icon: Zap, label: t('questionnaire.risk_high'), desc: t('questionnaire.risk_high_desc'), color: 'border-primary bg-red-50 text-primary' },
              ].map(({ value, icon: Icon, label, desc, color }) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setValue('tolerance_risque', value as 'low' | 'medium' | 'high')}
                  className={`flex flex-col items-center gap-2 p-3 rounded-xl border-2 transition-all text-center ${tolerance === value ? color + ' shadow-md' : 'border-modern-gray bg-white text-gray-500 hover:border-gray-300'}`}
                >
                  <Icon size={22} />
                  <span className="text-sm font-bold">{label}</span>
                  <span className="text-xs leading-tight">{desc}</span>
                </button>
              ))}
            </div>
            {errors.tolerance_risque && <p className="form-error mt-1">{t('questionnaire.select_option')}</p>}
          </div>
          <div>
            <label className="form-label mb-2 block">{t('questionnaire.products_held')}</label>
            <div className="flex flex-wrap gap-2">
              {PRODUITS_OPTIONS.map(({ value, label }) => {
                const checked = (watch('produits_detenus') ?? []).includes(value)
                return (
                  <button
                    key={value}
                    type="button"
                    onClick={() => toggleArray('produits_detenus', value)}
                    className={`px-3 py-1.5 rounded-full text-sm font-medium border transition-all ${checked ? 'bg-deep-blue text-white border-deep-blue' : 'bg-white text-gray-600 border-modern-gray hover:border-deep-blue'}`}
                  >
                    {label}
                  </button>
                )
              })}
            </div>
          </div>
        </div>
      ),
    },
    {
      title: STEP_TITLES[3],
      content: (
        <div className="space-y-5">
          <div>
            <label className="form-label mb-2 block">{t('questionnaire.your_projects')}</label>
            <div className="flex flex-wrap gap-2">
              {PROJETS_OPTIONS.map(({ value, label }) => {
                const checked = projetsValue.includes(value)
                return (
                  <button
                    key={value}
                    type="button"
                    onClick={() => toggleArray('projets', value)}
                    className={`px-3 py-1.5 rounded-full text-sm font-medium border transition-all ${checked ? 'bg-primary text-white border-primary' : 'bg-white text-gray-600 border-modern-gray hover:border-primary'}`}
                  >
                    {label}
                  </button>
                )
              })}
            </div>
          </div>
          <div>
            <label className="form-label mb-2 block">{t('questionnaire.your_priorities')}</label>
            <div className="flex flex-wrap gap-2">
              {PRIORITES_OPTIONS.map(({ value, label }) => {
                const checked = prioritesValue.includes(value)
                return (
                  <button
                    key={value}
                    type="button"
                    onClick={() => toggleArray('priorites', value)}
                    className={`px-3 py-1.5 rounded-full text-sm font-medium border transition-all ${checked ? 'bg-gold text-white border-gold' : 'bg-white text-gray-600 border-modern-gray hover:border-gold'}`}
                  >
                    {label}
                  </button>
                )
              })}
            </div>
          </div>
        </div>
      ),
    },
  ]

  return (
    <SidebarLayout>
      <div className="max-w-xl mx-auto py-6">
        <StepWizard
          steps={steps}
          onValidateStep={(i) => trigger(STEP_FIELDS[i])}
          onComplete={handleSubmit(onSubmit as any)}
          submitting={submitting}
          completeLabel={t('questionnaire.btn_submit')}
          submittingLabel={t('questionnaire.btn_analyzing')}
        />
      </div>
    </SidebarLayout>
  )
}
