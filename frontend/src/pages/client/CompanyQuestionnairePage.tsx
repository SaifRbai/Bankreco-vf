import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion } from 'framer-motion'
import { CheckCircle, CreditCard, Building2, ArrowRight, Tag } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import StepWizard, { type WizardStep } from '../../components/StepWizard'
import { useToastStore } from '../../components/Toast'
import { creditsApi, type Sector, type CreditOffer } from '../../api/credits'
import { useLocalized } from '../../hooks/useLocalized'

const schema = z.object({
  sector_id: z.coerce.number().min(1, 'Sélectionnez un secteur'),
  primary_need: z.enum(['investissement', 'trésorerie', 'équipement', 'immobilier', 'export'] as const, {
    errorMap: () => ({ message: 'Sélectionnez un besoin' }),
  }),
  company_age_years: z.coerce.number().min(0, 'Min 0').max(200, 'Max 200'),
  annual_revenue: z.coerce.number().positive('Doit être positif'),
  employee_count: z.coerce.number().min(1, 'Min 1'),
})

type FormData = z.infer<typeof schema>

const STEP_FIELDS: (keyof FormData)[][] = [
  ['sector_id', 'primary_need'],
  ['company_age_years', 'annual_revenue', 'employee_count'],
]

const NEED_OPTIONS: { value: FormData['primary_need']; labelKey: string }[] = [
  { value: 'investissement', labelKey: 'company_profile.need_investissement' },
  { value: 'trésorerie', labelKey: 'company_profile.need_tresorerie' },
  { value: 'équipement', labelKey: 'company_profile.need_equipement' },
  { value: 'immobilier', labelKey: 'company_profile.need_immobilier' },
  { value: 'export', labelKey: 'company_profile.need_export' },
]

export default function CompanyQuestionnairePage() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t, i18n } = useTranslation()
  const { getLocalized } = useLocalized()
  const [submitting, setSubmitting] = useState(false)
  const [done, setDone] = useState(false)
  const [sectors, setSectors] = useState<Sector[]>([])
  const [recommendedOffers, setRecommendedOffers] = useState<CreditOffer[]>([])

  const { register, handleSubmit, trigger, watch, setValue, formState: { errors } } =
    useForm<FormData>({ resolver: zodResolver(schema) as any })

  const selectedNeed = watch('primary_need')

  useEffect(() => {
    creditsApi.getSectors().then((r) => setSectors(r.data)).catch(() => {})
  }, [])

  async function onSubmit(data: FormData) {
    setSubmitting(true)
    try {
      await creditsApi.updateCompanyProfile({
        sector_id: data.sector_id,
        primary_need: data.primary_need,
        company_age_years: data.company_age_years,
        annual_revenue: data.annual_revenue,
        employee_count: data.employee_count,
      })
      // Fetch personalized recommendations right after saving
      try {
        const rec = await creditsApi.getRecommended()
        setRecommendedOffers(rec.data.offers.slice(0, 5))
      } catch {
        // non-blocking — success page still shows even if fetch fails
      }
      setDone(true)
    } catch {
      push(t('company_questionnaire.error_submit'), 'error')
    } finally {
      setSubmitting(false)
    }
  }

  const BADGE_COLORS: Record<string, string> = {
    'Idéal pour vous': 'bg-green-100 text-green-700',
    'Recommandé': 'bg-blue-100 text-blue-700',
    'Disponible': 'bg-amber-100 text-amber-700',
    'Offre générale': 'bg-gray-100 text-gray-500',
  }

  if (done) {
    return (
      <SidebarLayout>
        <div className="max-w-2xl mx-auto py-8 space-y-5">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-2xl shadow-2xl p-8 text-center space-y-4"
          >
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto">
              <CheckCircle size={36} className="text-green-600" />
            </div>
            <h2 className="text-2xl font-bold text-deep-blue">{t('company_questionnaire.success_title')}</h2>
            <p className="text-gray-500 text-sm">{t('company_questionnaire.success_subtitle')}</p>
          </motion.div>

          {recommendedOffers.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="space-y-3"
            >
              <p className="text-sm font-semibold text-gray-600 px-1">{t('company_questionnaire.your_offers')}</p>
              {recommendedOffers.map((offer) => (
                <div key={offer.id} className="bg-white rounded-xl border border-modern-gray shadow-sm p-4 space-y-2">
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div className="w-9 h-9 rounded-xl bg-deep-blue/10 flex items-center justify-center flex-shrink-0">
                        <CreditCard size={15} className="text-deep-blue" />
                      </div>
                      <div className="min-w-0">
                        <p className="font-semibold text-deep-blue text-sm truncate">{getLocalized(offer.title)}</p>
                        <div className="flex flex-wrap gap-1 mt-0.5">
                          {offer.sectors?.map((s) => (
                            <span key={s.id} className="inline-flex items-center gap-1 text-[10px] text-gray-400">
                              <Tag size={9} />{getLocalized(s.name)}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                    <div className="flex flex-col items-end gap-1 flex-shrink-0">
                      <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${BADGE_COLORS[offer.badge_label] ?? 'bg-gray-100 text-gray-500'}`}>
                        {offer.badge_label}
                      </span>
                      <span className="text-xs font-bold text-gold">{offer.score}/100</span>
                    </div>
                  </div>
                  <p className="text-xs text-gray-500 line-clamp-2">{offer.compatibility_reason}</p>
                  <div className="text-xs text-gray-400 flex flex-wrap gap-3">
                    <span>{Number(offer.min_amount).toLocaleString()} – {Number(offer.max_amount).toLocaleString()} TND</span>
                    <span>{offer.min_duration_months} – {offer.max_duration_months} mois</span>
                    <span>{offer.interest_rate}%</span>
                  </div>
                </div>
              ))}
            </motion.div>
          )}

          <button
            onClick={() => navigate('/client/credit-offers')}
            className="btn-primary w-full py-3 flex items-center justify-center gap-2"
          >
            <CreditCard size={18} /> {t('company_questionnaire.btn_see_offers')}
            <ArrowRight size={16} />
          </button>
        </div>
      </SidebarLayout>
    )
  }

  const steps: WizardStep[] = [
    {
      title: t('company_questionnaire.step_sector'),
      content: (
        <div className="space-y-5">
          <div>
            <label className="form-label">{t('company_profile.field_sector')} *</label>
            <select {...register('sector_id', { valueAsNumber: true })} className="form-input">
              <option value="">{t('common.select_placeholder')}</option>
              {sectors.map((s) => (
                <option key={s.id} value={s.id}>{getLocalized(s.name)}</option>
              ))}
            </select>
            {errors.sector_id && <p className="form-error">{errors.sector_id.message}</p>}
          </div>

          <div>
            <label className="form-label mb-2 block">{t('company_profile.field_need')} *</label>
            <div className="grid grid-cols-1 gap-2">
              {NEED_OPTIONS.map(({ value, labelKey }) => (
                <button
                  key={value}
                  type="button"
                  onClick={() => setValue('primary_need', value)}
                  className={`flex items-center gap-3 p-3 rounded-xl border-2 text-left transition-all text-sm font-medium ${
                    selectedNeed === value
                      ? 'border-deep-blue bg-deep-blue/5 text-deep-blue'
                      : 'border-modern-gray bg-white text-gray-600 hover:border-gray-300'
                  }`}
                >
                  <Building2 size={16} className="flex-shrink-0" />
                  {t(labelKey)}
                </button>
              ))}
            </div>
            {errors.primary_need && <p className="form-error mt-1">{errors.primary_need.message}</p>}
          </div>
        </div>
      ),
    },
    {
      title: t('company_questionnaire.step_financials'),
      content: (
        <div className="space-y-4">
          <div>
            <label className="form-label">{t('company_profile.field_age')} *</label>
            <input
              type="number"
              min={0}
              max={200}
              {...register('company_age_years')}
              className="form-input"
              placeholder="ex: 5"
            />
            {errors.company_age_years && <p className="form-error">{errors.company_age_years.message}</p>}
          </div>
          <div>
            <label className="form-label">{t('company_profile.field_revenue')} *</label>
            <input
              type="number"
              min={0}
              step="1000"
              {...register('annual_revenue')}
              className="form-input"
              placeholder="ex: 500000"
            />
            {errors.annual_revenue && <p className="form-error">{errors.annual_revenue.message}</p>}
          </div>
          <div>
            <label className="form-label">{t('company_profile.field_employees')} *</label>
            <input
              type="number"
              min={1}
              {...register('employee_count')}
              className="form-input"
              placeholder="ex: 25"
            />
            {errors.employee_count && <p className="form-error">{errors.employee_count.message}</p>}
          </div>
        </div>
      ),
    },
  ]

  return (
    <SidebarLayout>
      <div className="max-w-xl mx-auto py-6">
        <div className="mb-6">
          <h1 className="text-xl font-bold text-deep-blue">{t('company_questionnaire.page_title')}</h1>
          <p className="text-sm text-gray-500 mt-1">{t('company_questionnaire.page_subtitle')}</p>
        </div>
        <StepWizard
          steps={steps}
          onValidateStep={(i) => trigger(STEP_FIELDS[i])}
          onComplete={handleSubmit(onSubmit as any)}
          submitting={submitting}
          completeLabel={t('company_questionnaire.btn_submit')}
          submittingLabel={t('company_questionnaire.btn_saving')}
        />
      </div>
    </SidebarLayout>
  )
}
