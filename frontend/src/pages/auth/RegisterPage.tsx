import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import {
  User, Building2, Briefcase, Eye, EyeOff, ArrowRight,
  Loader2, Check, ArrowLeft, ChevronRight,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { authApi } from '../../api/auth'
import { creditsApi, type Sector } from '../../api/credits'
import { useAuthStore } from '../../store/authStore'
import { useLocalized } from '../../hooks/useLocalized'

type RoleChoice = 'client' | 'client_societe' | 'advisor'

// ── Password strength ─────────────────────────────────────────────────────────

function getStrength(p: string) {
  let s = 0
  if (p.length >= 8) s++
  if (p.length >= 12) s++
  if (/[A-Z]/.test(p)) s++
  if (/[0-9]/.test(p)) s++
  if (/[^A-Za-z0-9]/.test(p)) s++
  const labels = ['Très faible', 'Faible', 'Moyen', 'Fort', 'Très fort']
  const colors = ['bg-red-500', 'bg-orange-400', 'bg-yellow-400', 'bg-green-500', 'bg-emerald-500']
  return { score: s, label: labels[Math.min(s, 4)], color: colors[Math.min(s, 4)] }
}

function StrengthMeter({ password }: { password: string }) {
  if (!password) return null
  const { score, label, color } = getStrength(password)
  return (
    <div className="mt-1.5 space-y-1">
      <div className="flex gap-1">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className={`h-1 flex-1 rounded-full transition-colors ${i <= score ? color : 'bg-gray-200'}`} />
        ))}
      </div>
      <p className="text-[11px] text-gray-500">{label}</p>
    </div>
  )
}

// ── Zod schemas ───────────────────────────────────────────────────────────────

const commonFields = {
  username: z.string().min(3, 'Min 3 caractères'),
  email: z.string().email('Email invalide'),
  password: z.string().min(8, 'Min 8 caractères').regex(/[A-Z]/, 'Une majuscule requise').regex(/[0-9]/, 'Un chiffre requis'),
  confirm_password: z.string().min(1, 'Confirmation requise'),
  telephone: z.string().optional(),
}

const clientSchema = z.object({
  ...commonFields,
  date_naissance: z.string().optional(),
  address: z.string().optional(),
}).refine(d => d.password === d.confirm_password, { message: 'Les mots de passe ne correspondent pas', path: ['confirm_password'] })

const societeSchema = z.object({
  ...commonFields,
  address: z.string().optional(),
  fiscal_registration: z.string().optional(),
  sector_id: z.coerce.number().positive('Secteur requis').or(z.literal(0)).optional(),
  primary_need: z.string().optional(),
  company_age_years: z.coerce.number().min(0).optional().or(z.literal('')),
  annual_revenue: z.coerce.number().min(0).optional().or(z.literal('')),
  employee_count: z.coerce.number().min(0).optional().or(z.literal('')),
}).refine(d => d.password === d.confirm_password, { message: 'Les mots de passe ne correspondent pas', path: ['confirm_password'] })

const advisorSchema = z.object({
  ...commonFields,
  matricule: z.string().min(1, 'Matricule requis'),
  branch: z.string().min(1, 'Agence requise'),
}).refine(d => d.password === d.confirm_password, { message: 'Les mots de passe ne correspondent pas', path: ['confirm_password'] })

type ClientForm = z.infer<typeof clientSchema>
type SocieteForm = z.infer<typeof societeSchema>
type AdvisorForm = z.infer<typeof advisorSchema>

const NEEDS = [
  { value: 'investissement', label: 'Investissement' },
  { value: 'trésorerie',     label: 'Trésorerie'     },
  { value: 'équipement',     label: 'Équipement'      },
  { value: 'immobilier',     label: 'Immobilier'      },
  { value: 'export',         label: 'Export'          },
]

// ── Step 1 — Role selection ───────────────────────────────────────────────────

function RoleCard({
  icon: Icon, title, desc, selected, onClick,
}: { icon: typeof User; title: string; desc: string; selected: boolean; onClick: () => void }) {
  return (
    <motion.button
      type="button"
      whileHover={{ scale: 1.02 }}
      whileTap={{ scale: 0.98 }}
      onClick={onClick}
      className={`w-full text-left p-5 rounded-2xl border-2 transition-all ${
        selected
          ? 'border-[#C9A24B] bg-white/15 shadow-lg'
          : 'border-white/20 bg-white/5 hover:bg-white/10 hover:border-white/40'
      }`}
    >
      <div className="flex items-start gap-4">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center flex-shrink-0 ${
          selected ? 'bg-[#C9A24B]/20 text-[#C9A24B]' : 'bg-white/10 text-white/70'
        }`}>
          <Icon size={22} />
        </div>
        <div className="flex-1 min-w-0">
          <p className={`font-bold text-base ${selected ? 'text-white' : 'text-white/80'}`}>{title}</p>
          <p className="text-white/50 text-sm mt-0.5 leading-snug">{desc}</p>
        </div>
        <div className={`w-5 h-5 rounded-full border-2 flex-shrink-0 mt-0.5 flex items-center justify-center ${
          selected ? 'border-[#C9A24B] bg-[#C9A24B]' : 'border-white/30'
        }`}>
          {selected && <Check size={12} className="text-white" strokeWidth={3} />}
        </div>
      </div>
    </motion.button>
  )
}

// ── Shared form helpers ───────────────────────────────────────────────────────

function FormInput({
  label, error, children,
}: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-white/80 mb-1.5">{label}</label>
      {children}
      {error && <p className="mt-1 text-xs text-red-400">{error}</p>}
    </div>
  )
}

const inputCls = 'w-full px-4 py-2.5 bg-white/10 border border-white/40 rounded-xl text-white placeholder-white/50 focus:outline-none focus:border-[#C9A24B] focus:bg-white/15 transition-colors text-sm'
const selectCls = inputCls + ' [&>option]:text-gray-900'

// ── Step 2 — Client form ──────────────────────────────────────────────────────

function ClientFormStep({ onSuccess, onBack }: { onSuccess: (access: string, refresh: string) => void; onBack: () => void }) {
  const { t } = useTranslation()
  const [showPwd, setShowPwd] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const { register, handleSubmit, watch, formState: { errors } } = useForm<ClientForm>({
    resolver: zodResolver(clientSchema),
  })
  const pwd = watch('password', '')

  async function onSubmit(data: ClientForm) {
    setLoading(true)
    setError('')
    try {
      const payload: Record<string, unknown> = {
        role: 'client',
        username: data.username,
        email: data.email,
        password: data.password,
      }
      if (data.telephone) payload.telephone = data.telephone
      if (data.date_naissance) payload.date_naissance = data.date_naissance
      if (data.address) payload.address = data.address
      const res = await authApi.register(payload)
      onSuccess(res.data.access, res.data.refresh)
    } catch (err: unknown) {
      const e = err as { response?: { data?: Record<string, string | string[]> } }
      const d = e?.response?.data
      if (d) {
        const first = Object.values(d)[0]
        setError(Array.isArray(first) ? first[0] : (first ?? t('register.err_generic')))
      } else {
        setError(t('register.err_generic'))
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_fullname')} error={errors.username?.message}>
          <input {...register('username')} className={inputCls} placeholder="Jean Dupont" />
        </FormInput>
        <FormInput label={t('register.field_email')} error={errors.email?.message}>
          <input {...register('email')} type="email" className={inputCls} placeholder="email@example.com" />
        </FormInput>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_password')} error={errors.password?.message}>
          <div className="relative">
            <input {...register('password')} type={showPwd ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowPwd(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
          <StrengthMeter password={pwd} />
        </FormInput>
        <FormInput label={t('register.field_confirm_password')} error={errors.confirm_password?.message}>
          <div className="relative">
            <input {...register('confirm_password')} type={showConfirm ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowConfirm(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showConfirm ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
        </FormInput>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_phone')}>
          <input {...register('telephone')} className={inputCls} placeholder="+216 XX XXX XXX" />
        </FormInput>
        <FormInput label={t('register.field_dob')}>
          <input {...register('date_naissance')} type="date" className={inputCls} />
        </FormInput>
      </div>
      <FormInput label={t('register.field_address')}>
        <input {...register('address')} className={inputCls} placeholder="Rue, Ville, Code postal" />
      </FormInput>
      {error && <p className="text-red-400 text-sm bg-red-400/10 px-4 py-2.5 rounded-xl">{error}</p>}
      <div className="flex gap-3 pt-2">
        <button type="button" onClick={onBack} className="flex items-center gap-2 px-5 py-2.5 rounded-xl border border-white/20 text-white/70 hover:border-white/40 hover:text-white text-sm transition-colors">
          <ArrowLeft size={16} /> {t('register.btn_back')}
        </button>
        <button type="submit" disabled={loading} className="flex-1 flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-[#C8102E] hover:bg-[#A50D25] text-white font-semibold text-sm transition-colors disabled:opacity-60">
          {loading ? <><Loader2 size={16} className="animate-spin" /> Création...</> : <>{t('register.btn_create')} <ArrowRight size={16} /></>}
        </button>
      </div>
    </form>
  )
}

// ── Step 2 — Client Société form ──────────────────────────────────────────────

function SocieteFormStep({ onSuccess, onBack }: { onSuccess: (access: string, refresh: string) => void; onBack: () => void }) {
  const { t } = useTranslation()
  const [showPwd, setShowPwd] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [sectors, setSectors] = useState<Sector[]>([])

  useEffect(() => {
    creditsApi.getSectors().then(r => setSectors(r.data)).catch(() => {})
  }, [])

  const { getLocalized } = useLocalized()

  const { register, handleSubmit, watch, formState: { errors } } = useForm<SocieteForm>({
    resolver: zodResolver(societeSchema) as any,
  })
  const pwd = watch('password', '')

  async function onSubmit(data: SocieteForm) {
    setLoading(true)
    setError('')
    try {
      const payload: Record<string, unknown> = {
        role: 'client_societe',
        username: data.username,
        email: data.email,
        password: data.password,
      }
      if (data.telephone) payload.telephone = data.telephone
      if (data.address) payload.address = data.address
      if (data.fiscal_registration) payload.fiscal_registration = data.fiscal_registration
      if (data.sector_id) payload.sector_id = data.sector_id
      if (data.primary_need) payload.primary_need = data.primary_need
      if (data.company_age_years !== '' && data.company_age_years != null) payload.company_age_years = data.company_age_years
      if (data.annual_revenue !== '' && data.annual_revenue != null) payload.annual_revenue = data.annual_revenue
      if (data.employee_count !== '' && data.employee_count != null) payload.employee_count = data.employee_count
      const res = await authApi.register(payload)
      onSuccess(res.data.access, res.data.refresh)
    } catch (err: unknown) {
      const e = err as { response?: { data?: Record<string, string | string[]> } }
      const d = e?.response?.data
      if (d) {
        const first = Object.values(d)[0]
        setError(Array.isArray(first) ? first[0] : (first ?? t('register.err_generic')))
      } else {
        setError(t('register.err_generic'))
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit as any)} className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_company_name')} error={errors.username?.message}>
          <input {...register('username')} className={inputCls} placeholder="Ma Société SARL" />
        </FormInput>
        <FormInput label={t('register.field_email')} error={errors.email?.message}>
          <input {...register('email')} type="email" className={inputCls} placeholder="contact@societe.tn" />
        </FormInput>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_password')} error={errors.password?.message}>
          <div className="relative">
            <input {...register('password')} type={showPwd ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowPwd(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
          <StrengthMeter password={pwd} />
        </FormInput>
        <FormInput label={t('register.field_confirm_password')} error={errors.confirm_password?.message}>
          <div className="relative">
            <input {...register('confirm_password')} type={showConfirm ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowConfirm(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showConfirm ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
        </FormInput>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_phone')}>
          <input {...register('telephone')} className={inputCls} placeholder="+216 XX XXX XXX" />
        </FormInput>
        <FormInput label={t('register.field_fiscal')}>
          <input {...register('fiscal_registration')} className={inputCls} placeholder="ex: 1234567/A" />
        </FormInput>
      </div>
      <FormInput label={t('register.field_address')}>
        <input {...register('address')} className={inputCls} placeholder="Adresse du siège social" />
      </FormInput>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_sector')}>
          <select {...register('sector_id')} className={selectCls}>
            <option value="">Sélectionner...</option>
            {sectors.map(s => <option key={s.id} value={s.id}>{getLocalized(s.name)}</option>)}
          </select>
        </FormInput>
        <FormInput label={t('register.field_need')}>
          <select {...register('primary_need')} className={selectCls}>
            <option value="">Sélectionner...</option>
            {NEEDS.map(n => <option key={n.value} value={n.value}>{n.label}</option>)}
          </select>
        </FormInput>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <FormInput label={t('register.field_age')}>
          <input {...register('company_age_years')} type="number" min={0} className={inputCls} placeholder="ex: 5" />
        </FormInput>
        <FormInput label={t('register.field_revenue')}>
          <input {...register('annual_revenue')} type="number" min={0} className={inputCls} placeholder="ex: 500000" />
        </FormInput>
        <FormInput label={t('register.field_employees')}>
          <input {...register('employee_count')} type="number" min={0} className={inputCls} placeholder="ex: 25" />
        </FormInput>
      </div>
      {error && <p className="text-red-400 text-sm bg-red-400/10 px-4 py-2.5 rounded-xl">{error}</p>}
      <div className="flex gap-3 pt-2">
        <button type="button" onClick={onBack} className="flex items-center gap-2 px-5 py-2.5 rounded-xl border border-white/20 text-white/70 hover:border-white/40 hover:text-white text-sm transition-colors">
          <ArrowLeft size={16} /> {t('register.btn_back')}
        </button>
        <button type="submit" disabled={loading} className="flex-1 flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-[#C8102E] hover:bg-[#A50D25] text-white font-semibold text-sm transition-colors disabled:opacity-60">
          {loading ? <><Loader2 size={16} className="animate-spin" /> Création...</> : <>{t('register.btn_create')} <ArrowRight size={16} /></>}
        </button>
      </div>
    </form>
  )
}

// ── Step 2 — Advisor form ─────────────────────────────────────────────────────

function AdvisorFormStep({ onSuccess, onBack }: { onSuccess: (access: string, refresh: string) => void; onBack: () => void }) {
  const { t } = useTranslation()
  const [showPwd, setShowPwd] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const { register, handleSubmit, watch, formState: { errors } } = useForm<AdvisorForm>({
    resolver: zodResolver(advisorSchema),
  })
  const pwd = watch('password', '')

  async function onSubmit(data: AdvisorForm) {
    setLoading(true)
    setError('')
    try {
      const payload: Record<string, unknown> = {
        role: 'advisor',
        username: data.username,
        email: data.email,
        password: data.password,
        matricule: data.matricule,
        branch: data.branch,
      }
      if (data.telephone) payload.telephone = data.telephone
      const res = await authApi.register(payload)
      onSuccess(res.data.access, res.data.refresh)
    } catch (err: unknown) {
      const e = err as { response?: { data?: Record<string, string | string[]> } }
      const d = e?.response?.data
      if (d) {
        const first = Object.values(d)[0]
        setError(Array.isArray(first) ? first[0] : (first ?? t('register.err_generic')))
      } else {
        setError(t('register.err_generic'))
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_fullname')} error={errors.username?.message}>
          <input {...register('username')} className={inputCls} placeholder="Prénom Nom" />
        </FormInput>
        <FormInput label={t('register.field_email')} error={errors.email?.message}>
          <input {...register('email')} type="email" className={inputCls} placeholder="conseiller@bhbank.tn" />
        </FormInput>
      </div>
      <div className="grid grid-cols-2 gap-4">
        <FormInput label={t('register.field_password')} error={errors.password?.message}>
          <div className="relative">
            <input {...register('password')} type={showPwd ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowPwd(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showPwd ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
          <StrengthMeter password={pwd} />
        </FormInput>
        <FormInput label={t('register.field_confirm_password')} error={errors.confirm_password?.message}>
          <div className="relative">
            <input {...register('confirm_password')} type={showConfirm ? 'text' : 'password'} className={inputCls + ' pr-10'} placeholder="••••••••" />
            <button type="button" onClick={() => setShowConfirm(v => !v)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/40 hover:text-white/70">
              {showConfirm ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>
        </FormInput>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <FormInput label={t('register.field_matricule')} error={errors.matricule?.message}>
          <input {...register('matricule')} className={inputCls} placeholder="ex: BH-2024-001" />
        </FormInput>
        <FormInput label={t('register.field_branch')} error={errors.branch?.message}>
          <input {...register('branch')} className={inputCls} placeholder="ex: Tunis Centre" />
        </FormInput>
        <FormInput label={t('register.field_phone')}>
          <input {...register('telephone')} className={inputCls} placeholder="+216 XX XXX XXX" />
        </FormInput>
      </div>
      {error && <p className="text-red-400 text-sm bg-red-400/10 px-4 py-2.5 rounded-xl">{error}</p>}
      <div className="flex gap-3 pt-2">
        <button type="button" onClick={onBack} className="flex items-center gap-2 px-5 py-2.5 rounded-xl border border-white/20 text-white/70 hover:border-white/40 hover:text-white text-sm transition-colors">
          <ArrowLeft size={16} /> {t('register.btn_back')}
        </button>
        <button type="submit" disabled={loading} className="flex-1 flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-[#C8102E] hover:bg-[#A50D25] text-white font-semibold text-sm transition-colors disabled:opacity-60">
          {loading ? <><Loader2 size={16} className="animate-spin" /> Création...</> : <>{t('register.btn_create')} <ArrowRight size={16} /></>}
        </button>
      </div>
    </form>
  )
}

// ── Main page ─────────────────────────────────────────────────────────────────

export default function RegisterPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [step, setStep] = useState<1 | 2>(1)
  const [role, setRole] = useState<RoleChoice>('client')
  const [done, setDone] = useState(false)

  function handleSuccess(access: string, refresh: string) {
    login(access, refresh)
    setDone(true)
    setTimeout(() => {
      if (role === 'advisor') navigate('/advisor/portfolio')
      else navigate('/client/dashboard')
    }, 1200)
  }

  const roleCards: { role: RoleChoice; icon: typeof User; titleKey: string; descKey: string }[] = [
    { role: 'client',         icon: User,      titleKey: 'register.role_client_title',   descKey: 'register.role_client_desc'   },
    { role: 'client_societe', icon: Building2, titleKey: 'register.role_societe_title',  descKey: 'register.role_societe_desc'  },
    { role: 'advisor',        icon: Briefcase, titleKey: 'register.role_advisor_title',  descKey: 'register.role_advisor_desc'  },
  ]

  return (
    <div
      className="min-h-screen flex items-center justify-center relative overflow-hidden px-4 py-10"
      style={{ background: 'linear-gradient(135deg, #1E3A5F 0%, #111827 55%, #8B0015 100%)' }}
    >
      {/* Background blobs */}
      <motion.div
        animate={{ scale: [1, 1.2, 1], rotate: [0, 10, 0] }}
        transition={{ duration: 12, repeat: Infinity, ease: 'easeInOut' }}
        className="absolute top-0 right-0 w-96 h-96 rounded-full pointer-events-none"
        style={{ background: 'radial-gradient(circle, rgba(200,16,46,0.12), transparent 70%)' }}
      />
      <motion.div
        animate={{ scale: [1.1, 1, 1.1], rotate: [8, 0, 8] }}
        transition={{ duration: 14, repeat: Infinity, ease: 'easeInOut' }}
        className="absolute bottom-0 left-0 w-96 h-96 rounded-full pointer-events-none"
        style={{ background: 'radial-gradient(circle, rgba(201,162,75,0.10), transparent 65%)' }}
      />

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-2xl relative"
      >
        {/* Header */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-3 mb-4">
            <div className="w-12 h-12 rounded-2xl bg-white shadow-lg flex items-center justify-center">
              <img src="/logo.png" alt="BH BANK" className="w-10 h-10 object-contain" />
            </div>
            <span className="text-2xl font-extrabold text-white tracking-tight">
              BH <span className="text-[#C8102E]">BANK</span>
            </span>
          </div>
          <h1 className="text-3xl font-extrabold text-white">{t('register.page_title')}</h1>
          <div className="flex items-center justify-center gap-2 mt-3">
            {[1, 2].map(s => (
              <div key={s} className="flex items-center gap-2">
                <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${
                  step >= s ? 'bg-[#C8102E] text-white' : 'bg-white/15 text-white/40'
                }`}>
                  {step > s ? <Check size={14} strokeWidth={3} /> : s}
                </div>
                {s < 2 && <div className={`w-10 h-0.5 rounded-full transition-colors ${step > s ? 'bg-[#C8102E]' : 'bg-white/20'}`} />}
              </div>
            ))}
          </div>
        </div>

        {/* Card */}
        <div className="bg-white/10 backdrop-blur-sm border border-white/20 rounded-3xl p-8">
          <AnimatePresence mode="wait">
            {done ? (
              <motion.div
                key="done"
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="text-center py-8"
              >
                <div className="w-16 h-16 bg-green-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Check size={32} className="text-green-400" strokeWidth={2.5} />
                </div>
                <p className="text-white text-xl font-bold">{t('register.success')}</p>
                <p className="text-white/50 text-sm mt-2">Redirection en cours...</p>
              </motion.div>
            ) : step === 1 ? (
              <motion.div key="step1" initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }}>
                <h2 className="text-lg font-bold text-white mb-5">{t('register.step1_title')}</h2>
                <div className="space-y-3">
                  {roleCards.map(rc => (
                    <RoleCard
                      key={rc.role}
                      icon={rc.icon}
                      title={t(rc.titleKey)}
                      desc={t(rc.descKey)}
                      selected={role === rc.role}
                      onClick={() => setRole(rc.role)}
                    />
                  ))}
                </div>
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="mt-6 w-full flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-[#C8102E] hover:bg-[#A50D25] text-white font-semibold transition-colors"
                >
                  {t('register.btn_continue')} <ChevronRight size={18} />
                </button>
              </motion.div>
            ) : (
              <motion.div key="step2" initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -20 }}>
                <h2 className="text-lg font-bold text-white mb-5">{t('register.step2_title')}</h2>
                {role === 'client' && <ClientFormStep onSuccess={handleSuccess} onBack={() => setStep(1)} />}
                {role === 'client_societe' && <SocieteFormStep onSuccess={handleSuccess} onBack={() => setStep(1)} />}
                {role === 'advisor' && <AdvisorFormStep onSuccess={handleSuccess} onBack={() => setStep(1)} />}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Footer link */}
        {!done && (
          <p className="text-center text-white/50 text-sm mt-5">
            {t('register.already_have_account')}{' '}
            <a href="/login" className="text-[#C9A24B] font-semibold hover:underline">
              {t('register.link_login')}
            </a>
          </p>
        )}
      </motion.div>
    </div>
  )
}
