import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { UserPlus, ArrowLeft, CheckCircle, RotateCcw, Building2, User, Copy, Check } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'
import { creditsApi, type Sector } from '../../api/credits'

const NEEDS = [
  { value: 'investissement', label: 'Investissement' },
  { value: 'trésorerie', label: 'Trésorerie' },
  { value: 'équipement', label: 'Équipement' },
  { value: 'immobilier', label: 'Immobilier' },
  { value: 'export', label: 'Export' },
]

const baseSchema = z.object({
  username:            z.string().min(3, 'Min 3 caractères').max(50),
  email:               z.string().email('Email invalide'),
  role:                z.enum(['client', 'client_societe', 'advisor', 'admin']),
  telephone:           z.string().optional(),
  client_type:         z.enum(['individual', 'company']).default('individual'),

  // Individual fields
  date_naissance:      z.string().optional(),
  situation_familiale: z.enum(['single', 'married', 'divorced', 'widowed']).optional(),
  situation_pro:       z.enum(['employed', 'self_employed', 'unemployed', 'retired', 'student']).optional(),
  revenus_net:         z.coerce.number().positive().optional().or(z.literal('')),
  nb_enfants:          z.coerce.number().min(0).optional().or(z.literal('')),

  // Advisor fields
  matricule:           z.string().optional(),
  branch:              z.string().optional(),

  // Company profile fields
  sector_id:           z.coerce.number().positive().optional().or(z.literal('')),
  company_age_years:   z.coerce.number().min(0).optional().or(z.literal('')),
  annual_revenue:      z.coerce.number().min(0).optional().or(z.literal('')),
  employee_count:      z.coerce.number().min(0).optional().or(z.literal('')),
  primary_need:        z.string().optional(),
})

type FormData = z.infer<typeof baseSchema>
interface SuccessState { email: string; username: string; emailSent: boolean; tempPassword?: string }

export default function CreateUserPage() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const { t } = useTranslation()
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState<SuccessState | null>(null)
  const [sectors, setSectors] = useState<Sector[]>([])
  const [copied, setCopied] = useState(false)

  useEffect(() => {
    creditsApi.getSectors().then(res => setSectors(res.data)).catch(() => {})
  }, [])

  const { register, handleSubmit, watch, reset, setValue, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(baseSchema),
    defaultValues: { role: 'client', client_type: 'individual' },
  })

  const role = watch('role')
  const clientType = watch('client_type')


  async function onSubmit(data: FormData) {
    setSubmitting(true)
    try {
      const effectiveRole =
        data.role === 'client' && data.client_type === 'company' ? 'client_societe' : data.role

      const payload: Record<string, unknown> = {
        username: data.username,
        email: data.email,
        role: effectiveRole,
      }
      if (data.telephone) payload.telephone = data.telephone

      if (data.role === 'client') {
        if (data.client_type === 'individual') {
          if (data.date_naissance) payload.date_naissance = data.date_naissance
          if (data.situation_familiale) payload.situation_familiale = data.situation_familiale
          if (data.situation_pro) payload.situation_pro = data.situation_pro
          if (data.revenus_net !== '' && data.revenus_net !== undefined) payload.revenus_net = data.revenus_net
          if (data.nb_enfants !== '' && data.nb_enfants !== undefined) payload.nb_enfants = data.nb_enfants
        } else {
          if (data.sector_id !== '' && data.sector_id !== undefined) payload.sector_id = data.sector_id
          if (data.company_age_years !== '' && data.company_age_years !== undefined) payload.company_age_years = data.company_age_years
          if (data.annual_revenue !== '' && data.annual_revenue !== undefined) payload.annual_revenue = data.annual_revenue
          if (data.employee_count !== '' && data.employee_count !== undefined) payload.employee_count = data.employee_count
          if (data.primary_need) payload.primary_need = data.primary_need
        }
      }

      if (data.role === 'client_societe') {
        if (data.sector_id !== '' && data.sector_id !== undefined) payload.sector_id = data.sector_id
        if (data.company_age_years !== '' && data.company_age_years !== undefined) payload.company_age_years = data.company_age_years
        if (data.annual_revenue !== '' && data.annual_revenue !== undefined) payload.annual_revenue = data.annual_revenue
        if (data.employee_count !== '' && data.employee_count !== undefined) payload.employee_count = data.employee_count
        if (data.primary_need) payload.primary_need = data.primary_need
      }

      if (data.role === 'advisor') {
        if (!data.matricule) { push(t('create_user.err_matricule'), 'error'); setSubmitting(false); return }
        if (!data.branch)    { push(t('create_user.err_branch'),    'error'); setSubmitting(false); return }
        payload.matricule = data.matricule
        payload.branch = data.branch
      }

      const res = await adminApi.createUser(payload)
      setSuccess({
        email: data.email,
        username: data.username,
        emailSent: res.data.email_sent !== false,
        tempPassword: res.data.temp_password ?? undefined,
      })
    } catch (err: any) {
      const msg = err?.response?.data?.detail ?? err?.response?.data?.email?.[0] ?? t('create_user.err_create')
      push(msg, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  if (success) {
    return (
      <SidebarLayout>
        <div className="max-w-lg mx-auto py-10">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="bg-white rounded-2xl shadow-2xl p-8 text-center space-y-5"
          >
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto">
              <CheckCircle size={36} className="text-green-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-deep-blue">{t('create_user.success_title')}</h2>
              <p className="text-sm text-gray-500 mt-2">
                {success.emailSent
                  ? `Compte créé. Un email a été envoyé à ${success.email}.`
                  : `Compte créé pour ${success.email}. L'envoi d'email a échoué — communiquez le mot de passe ci-dessous.`}
              </p>
            </div>
            {success.tempPassword && (
              <div className="bg-amber-50 border border-amber-300 rounded-xl p-4 text-left space-y-2">
                <p className="text-xs font-semibold text-amber-700 uppercase tracking-wide">Mot de passe temporaire</p>
                <div className="flex items-center gap-2">
                  <code className="flex-1 font-mono text-base font-bold text-amber-900 bg-amber-100 px-3 py-1.5 rounded-lg select-all">{success.tempPassword}</code>
                  <button
                    onClick={() => { navigator.clipboard.writeText(success.tempPassword!); setCopied(true); setTimeout(() => setCopied(false), 2000) }}
                    className="p-2 rounded-lg border border-amber-300 hover:bg-amber-100 transition-colors text-amber-700"
                    title="Copier"
                  >
                    {copied ? <Check size={16} /> : <Copy size={16} />}
                  </button>
                </div>
                <p className="text-xs text-amber-600">L'utilisateur devra changer ce mot de passe à la première connexion.</p>
              </div>
            )}
            <div className="flex flex-col gap-3 pt-2">
              <button
                onClick={() => { setSuccess(null); reset() }}
                className="w-full flex items-center justify-center gap-2 btn-outline py-2.5 text-sm"
              >
                <RotateCcw size={15} /> {t('create_user.btn_create_another')}
              </button>
              <button onClick={() => navigate('/admin/users')} className="w-full btn-primary py-2.5 text-sm">
                {t('create_user.btn_back')}
              </button>
            </div>
          </motion.div>
        </div>
      </SidebarLayout>
    )
  }

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="max-w-xl mx-auto py-6 pb-10">
          <button
            onClick={() => navigate('/admin/users')}
            className="flex items-center gap-1.5 text-sm text-gray-500 hover:text-deep-blue mb-5 transition-colors"
          >
            <ArrowLeft size={16} /> {t('create_user.btn_back')}
          </button>

          <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-deep-blue to-primary flex items-center justify-center">
                <UserPlus size={20} className="text-white" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-deep-blue">{t('create_user.title')}</h1>
                <p className="text-xs text-gray-500">{t('create_user.subtitle')}</p>
              </div>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
              <div className="grid grid-cols-2 gap-4">
                <div className="col-span-2 sm:col-span-1">
                  <label className="form-label">{t('create_user.field_username')}</label>
                  <input {...register('username')} className="form-input" placeholder={t('create_user.field_username_ph')} />
                  {errors.username && <p className="form-error">{errors.username.message}</p>}
                </div>
                <div className="col-span-2 sm:col-span-1">
                  <label className="form-label">{t('create_user.field_email')}</label>
                  <input type="email" {...register('email')} className="form-input" placeholder={t('create_user.field_email_ph')} />
                  {errors.email && <p className="form-error">{errors.email.message}</p>}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="form-label">{t('create_user.field_role')}</label>
                  <select {...register('role')} className="form-input">
                    <option value="client">{t('roles.client')}</option>
                    <option value="advisor">{t('roles.advisor')}</option>
                    <option value="admin">{t('roles.admin')}</option>
                  </select>
                </div>
                <div>
                  <label className="form-label">{t('create_user.field_phone')}</label>
                  <input {...register('telephone')} className="form-input" placeholder={t('create_user.field_phone_ph')} />
                </div>
              </div>

              <AnimatePresence mode="wait">
                {role === 'client' && (
                  <motion.div
                    key="client"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="border-t border-modern-gray pt-4 space-y-4">
                      {/* Toggle individual/company — only for role=client */}
                      {role === 'client' && (
                        <div>
                          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
                            {t('create_user.section_client_type')}
                          </p>
                          <div className="flex gap-2">
                            <button
                              type="button"
                              onClick={() => setValue('client_type', 'individual')}
                              className={`flex items-center gap-2 flex-1 justify-center px-4 py-2.5 rounded-xl border text-sm font-medium transition-colors ${
                                clientType === 'individual'
                                  ? 'bg-deep-blue text-white border-deep-blue'
                                  : 'bg-white text-gray-600 border-gray-200 hover:border-deep-blue hover:text-deep-blue'
                              }`}
                            >
                              <User size={15} />
                              {t('create_user.client_type_individual')}
                            </button>
                            <button
                              type="button"
                              onClick={() => setValue('client_type', 'company')}
                              className={`flex items-center gap-2 flex-1 justify-center px-4 py-2.5 rounded-xl border text-sm font-medium transition-colors ${
                                clientType === 'company'
                                  ? 'bg-deep-blue text-white border-deep-blue'
                                  : 'bg-white text-gray-600 border-gray-200 hover:border-deep-blue hover:text-deep-blue'
                              }`}
                            >
                              <Building2 size={15} />
                              {t('create_user.client_type_company')}
                            </button>
                          </div>
                        </div>
                      )}

                      <AnimatePresence mode="wait">
                        {clientType === 'individual' && (
                          <motion.div
                            key="individual"
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            exit={{ opacity: 0, height: 0 }}
                            className="overflow-hidden space-y-4"
                          >
                            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                              {t('create_user.section_client')}
                            </p>
                            <div className="grid grid-cols-2 gap-4">
                              <div>
                                <label className="form-label">{t('create_user.field_dob')}</label>
                                <input type="date" {...register('date_naissance')} className="form-input" />
                              </div>
                              <div>
                                <label className="form-label">{t('create_user.field_children')}</label>
                                <input type="number" min={0} {...register('nb_enfants')} className="form-input" placeholder="0" />
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-4">
                              <div>
                                <label className="form-label">{t('create_user.field_family')}</label>
                                <select {...register('situation_familiale')} className="form-input">
                                  <option value="">{t('common.select_placeholder')}</option>
                                  <option value="single">{t('family_status.single')}</option>
                                  <option value="married">{t('family_status.married')}</option>
                                  <option value="divorced">{t('family_status.divorced')}</option>
                                  <option value="widowed">{t('family_status.widowed')}</option>
                                </select>
                              </div>
                              <div>
                                <label className="form-label">{t('create_user.field_job')}</label>
                                <select {...register('situation_pro')} className="form-input">
                                  <option value="">{t('common.select_placeholder')}</option>
                                  <option value="employed">{t('job_status.employed')}</option>
                                  <option value="self_employed">{t('job_status.self_employed')}</option>
                                  <option value="unemployed">{t('job_status.unemployed')}</option>
                                  <option value="retired">{t('job_status.retired')}</option>
                                  <option value="student">{t('job_status.student')}</option>
                                </select>
                              </div>
                            </div>
                            <div>
                              <label className="form-label">{t('create_user.field_income')}</label>
                              <input type="number" min={0} {...register('revenus_net')} className="form-input" placeholder={t('create_user.field_income_ph')} />
                            </div>
                          </motion.div>
                        )}

                        {clientType === 'company' && (
                          <motion.div
                            key="company"
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            exit={{ opacity: 0, height: 0 }}
                            className="overflow-hidden space-y-4"
                          >
                            <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                              {t('create_user.section_company')}
                            </p>
                            <div className="grid grid-cols-2 gap-4">
                              <div className="col-span-2">
                                <label className="form-label">{t('create_user.field_sector')}</label>
                                <select {...register('sector_id')} className="form-input">
                                  <option value="">{t('create_user.field_sector_ph')}</option>
                                  {sectors.map(s => (
                                    <option key={s.id} value={s.id}>{s.name}</option>
                                  ))}
                                </select>
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-4">
                              <div>
                                <label className="form-label">{t('create_user.field_company_age')}</label>
                                <input type="number" min={0} {...register('company_age_years')} className="form-input" placeholder="ex: 5" />
                              </div>
                              <div>
                                <label className="form-label">{t('create_user.field_employee_count')}</label>
                                <input type="number" min={0} {...register('employee_count')} className="form-input" placeholder="ex: 20" />
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-4">
                              <div>
                                <label className="form-label">{t('create_user.field_annual_revenue')}</label>
                                <input type="number" min={0} {...register('annual_revenue')} className="form-input" placeholder="ex: 500000" />
                              </div>
                              <div>
                                <label className="form-label">{t('create_user.field_primary_need')}</label>
                                <select {...register('primary_need')} className="form-input">
                                  <option value="">{t('common.select_placeholder')}</option>
                                  {NEEDS.map(n => (
                                    <option key={n.value} value={n.value}>{n.label}</option>
                                  ))}
                                </select>
                              </div>
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </div>
                  </motion.div>
                )}

                {role === 'advisor' && (
                  <motion.div
                    key="advisor"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="border-t border-modern-gray pt-4 space-y-4">
                      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">{t('create_user.section_advisor')}</p>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="form-label">{t('create_user.field_matricule')}</label>
                          <input {...register('matricule')} className="form-input" placeholder={t('create_user.field_matricule_ph')} />
                        </div>
                        <div>
                          <label className="form-label">{t('create_user.field_branch')}</label>
                          <input {...register('branch')} className="form-input" placeholder={t('create_user.field_branch_ph')} />
                        </div>
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              <div className="flex gap-3 pt-2 border-t border-modern-gray">
                <button
                  type="button"
                  onClick={() => navigate('/admin/users')}
                  className="flex-1 btn-outline text-sm py-2.5"
                >
                  {t('common.cancel')}
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="flex-1 btn-primary text-sm py-2.5 disabled:opacity-60"
                >
                  {submitting ? (
                    <span className="flex items-center justify-center gap-2">
                      <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z" />
                      </svg>
                      {t('create_user.btn_creating')}
                    </span>
                  ) : t('create_user.btn_create')}
                </button>
              </div>
            </form>
          </div>
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
