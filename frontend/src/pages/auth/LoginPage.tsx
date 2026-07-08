import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import {
  Mail, Lock, Loader2, Eye, EyeOff, ShieldCheck, Sparkles, BarChart3, ArrowRight, Wifi,
  CheckCircle, XCircle,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { authApi } from '../../api/auth'
import { useAuthStore } from '../../store/authStore'

const schema = z.object({
  email: z.string().email('Email invalide').min(1, 'Email requis'),
  password: z.string().min(1, 'Mot de passe requis'),
})
type FormData = z.infer<typeof schema>

export default function LoginPage() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [showPwd, setShowPwd] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [locked, setLocked] = useState(false)

  // Forgot password modal state
  const [forgotOpen, setForgotOpen] = useState(false)
  const [forgotEmail, setForgotEmail] = useState('')
  const [forgotLoading, setForgotLoading] = useState(false)
  const [forgotSuccess, setForgotSuccess] = useState(false)
  const [forgotSuccessMessage, setForgotSuccessMessage] = useState('')
  const [forgotError, setForgotError] = useState('')

  function openForgot() {
    setForgotOpen(true)
    setForgotEmail('')
    setForgotSuccess(false)
    setForgotSuccessMessage('')
    setForgotError('')
  }

  function closeForgot() {
    setForgotOpen(false)
    setForgotSuccess(false)
    setForgotSuccessMessage('')
    setForgotError('')
  }

  async function handleForgotSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!forgotEmail.trim()) return
    setForgotLoading(true)
    setForgotError('')
    try {
      const res = await authApi.forgotPassword(forgotEmail.trim())
      setForgotSuccessMessage(res.data.detail)
      setForgotSuccess(true)
    } catch (err: unknown) {
      const e = err as { response?: { data?: { email?: string; detail?: string } } }
      const msg = e?.response?.data?.detail || e?.response?.data?.email || t('login.forgot_error_generic')
      setForgotError(msg)
    } finally {
      setForgotLoading(false)
    }
  }

  const features = [
    { icon: Sparkles,    label: t('login.feature_1') },
    { icon: BarChart3,   label: t('login.feature_2') },
    { icon: ShieldCheck, label: t('login.feature_3') },
  ]

  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  async function onSubmit(data: FormData) {
    setLoading(true)
    setError('')
    try {
      const res = await authApi.login(data.email, data.password)
      const { access, refresh } = res.data
      login(access, refresh)
      const user = useAuthStore.getState().user
        if (user?.must_change_password) navigate('/change-password')
        else if (user?.role === 'admin') navigate('/admin/dashboard')
        else if (user?.role === 'advisor') navigate('/advisor/portfolio')
        else navigate('/client/dashboard')
    } catch (err: unknown) {
      const e = err as { response?: { status?: number; data?: { non_field_errors?: string[]; detail?: string } } }
      if (e?.response?.status === 403) {
        setLocked(true)
      } else {
        // Tenter de récupérer le message d'erreur depuis l'API
        const apiError = e?.response?.data?.non_field_errors?.[0] || e?.response?.data?.detail || t('login.error_credentials')
        setError(apiError)
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex bg-surface">
      {/* ═══════════════════════════════ Left panel — hero */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.6 }}
        className="hidden lg:flex w-[55%] flex-col relative overflow-hidden bg-gradient-deep"
      >
        {/* Grid overlay */}
        <div
          className="absolute inset-0 opacity-[0.07]"
          style={{
            backgroundImage:
              'linear-gradient(rgba(255,255,255,1) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,1) 1px, transparent 1px)',
            backgroundSize: '48px 48px',
            maskImage: 'radial-gradient(ellipse at center, black 40%, transparent 75%)',
          }}
        />

        {/* Animated blobs */}
        <motion.div
          animate={{ scale: [1, 1.15, 1], rotate: [0, 8, 0] }}
          transition={{ duration: 14, repeat: Infinity, ease: 'easeInOut' }}
          className="absolute -top-32 -right-24 w-[520px] h-[520px] rounded-full opacity-30"
          style={{ background: 'radial-gradient(circle, #C8102E 0%, transparent 65%)' }}
        />
        <motion.div
          animate={{ scale: [1.1, 1, 1.1], rotate: [10, 0, 10] }}
          transition={{ duration: 16, repeat: Infinity, ease: 'easeInOut' }}
          className="absolute -bottom-40 -left-20 w-[560px] h-[560px] rounded-full opacity-25"
          style={{ background: 'radial-gradient(circle, #C9A24B 0%, transparent 60%)' }}
        />
        <div className="absolute inset-0 bg-noise opacity-40 mix-blend-overlay pointer-events-none" />

        {/* Top branding bar */}
        <div className="relative z-10 flex items-center justify-between px-12 pt-10">
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
            className="flex items-center gap-3"
          >
            <div className="w-12 h-12 rounded-2xl bg-white shadow-glow-red flex items-center justify-center">
              <img src="/logo.png" alt="BH BANK" className="w-10 h-10 object-contain" />
            </div>
            <div>
              <p className="text-white font-display font-extrabold text-xl tracking-tight leading-none">
                BH BANK
              </p>
              <p className="text-white/50 text-[10px] uppercase tracking-[0.22em] mt-1">
                {t('login.bank_subtitle')}
              </p>
            </div>
          </motion.div>
          <a
            href="https://www.bhbank.tn/"
            target="_blank"
            rel="noopener noreferrer"
            className="text-white/60 hover:text-white text-xs font-medium link-underline"
          >
            {t('login.bank_link')}
          </a>
        </div>

        {/* Hero content */}
        <div className="relative z-10 flex-1 flex flex-col justify-center px-12 pb-10">
          <motion.div
            initial={{ opacity: 0, y: 24 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15, duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
            className="max-w-xl"
          >
            <span className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/10 border border-white/15 backdrop-blur-sm">
              <span className="relative flex h-2 w-2">
                <span className="absolute inline-flex h-full w-full rounded-full bg-primary opacity-75 animate-ping" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-primary" />
              </span>
              <span className="text-[11px] uppercase tracking-[0.18em] text-white/85 font-semibold">
                {t('login.hero_badge')}
              </span>
            </span>
            <h1 className="mt-6 text-5xl xl:text-6xl font-display font-extrabold text-white leading-[1.04] text-balance">
              {t('login.hero_title_1')}<br />
              {t('login.hero_title_2')} <span className="relative inline-block">
                <span className="bg-gradient-to-r from-primary-300 via-primary to-gold bg-clip-text text-transparent">{t('login.hero_title_highlight')}</span>
                <svg className="absolute -bottom-2 left-0 w-full" viewBox="0 0 200 8" preserveAspectRatio="none">
                  <motion.path
                    d="M2 5 Q 50 1 100 5 T 198 5"
                    stroke="url(#underline-gradient)" strokeWidth="3" strokeLinecap="round" fill="none"
                    initial={{ pathLength: 0 }} animate={{ pathLength: 1 }}
                    transition={{ delay: 0.9, duration: 1.2, ease: 'easeOut' }}
                  />
                  <defs>
                    <linearGradient id="underline-gradient" x1="0" x2="1">
                      <stop offset="0%" stopColor="#F19298" />
                      <stop offset="50%" stopColor="#C8102E" />
                      <stop offset="100%" stopColor="#C9A24B" />
                    </linearGradient>
                  </defs>
                </svg>
              </span>
            </h1>
            <p className="mt-6 text-white/70 text-lg leading-relaxed max-w-md text-pretty">
              {t('login.hero_subtitle')}
            </p>

            <ul className="mt-10 space-y-3.5">
              {features.map((f, i) => (
                <motion.li
                  key={f.label}
                  initial={{ opacity: 0, x: -16 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.4 + i * 0.1, duration: 0.5 }}
                  className="flex items-center gap-3"
                >
                  <span className="flex items-center justify-center w-9 h-9 rounded-xl bg-white/10 border border-white/10 backdrop-blur-sm">
                    <f.icon size={16} className="text-gold-light" />
                  </span>
                  <span className="text-white/85 text-sm font-medium">{f.label}</span>
                </motion.li>
              ))}
            </ul>

            {/* Stats row */}
            <motion.div
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.85, duration: 0.6 }}
              className="mt-12 grid grid-cols-3 gap-6 max-w-md pt-6 border-t border-white/10"
            >
              {[
                { v: '20+', l: t('login.stat_products') },
                { v: '6',   l: t('login.stat_segments') },
                { v: '99%', l: t('login.stat_satisfaction') },
              ].map((s) => (
                <div key={s.l}>
                  <p className="text-3xl font-display font-extrabold text-white tracking-tight">{s.v}</p>
                  <p className="text-[10px] uppercase tracking-[0.18em] text-white/45 mt-1">{s.l}</p>
                </div>
              ))}
            </motion.div>
          </motion.div>
        </div>

        {/* Floating premium card mockup */}
        <motion.div
          initial={{ opacity: 0, y: 40, rotate: -8 }}
          animate={{ opacity: 1, y: 0, rotate: -8 }}
          transition={{ delay: 0.5, duration: 0.9, ease: [0.22, 1, 0.36, 1] }}
          className="absolute hidden xl:block bottom-12 right-12 w-80 z-20"
        >
          <motion.div
            animate={{ y: [0, -10, 0] }}
            transition={{ duration: 5, repeat: Infinity, ease: 'easeInOut' }}
            className="relative w-full aspect-[1.586/1] rounded-3xl p-6 overflow-hidden shadow-[0_30px_80px_-20px_rgba(200,16,46,0.5)]"
            style={{
              background: 'linear-gradient(135deg, #C8102E 0%, #8B0015 50%, #6B0010 100%)',
            }}
          >
            {/* Card noise + shine */}
            <div className="absolute inset-0 bg-noise opacity-30 mix-blend-overlay" />
            <motion.div
              animate={{ x: ['-100%', '200%'] }}
              transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut', repeatDelay: 2 }}
              className="absolute inset-y-0 w-1/3 bg-gradient-to-r from-transparent via-white/25 to-transparent skew-x-12"
            />

            {/* Top row */}
            <div className="relative z-10 flex items-start justify-between">
              <div className="w-10 h-10 rounded-lg bg-white/95 flex items-center justify-center">
                <img src="/logo.png" alt="BH" className="w-8 h-8 object-contain" />
              </div>
              <Wifi size={20} className="text-white/80 rotate-90" />
            </div>

            {/* Chip */}
            <div className="relative z-10 mt-5 w-12 h-9 rounded-md bg-gradient-to-br from-gold-light via-gold to-gold-dark shadow-inner">
              <div className="grid grid-cols-3 gap-px p-1 h-full">
                {Array.from({ length: 9 }).map((_, i) => (
                  <span key={i} className="bg-gold-dark/30 rounded-sm" />
                ))}
              </div>
            </div>

            {/* Number */}
            <p className="relative z-10 mt-4 text-white text-xl tracking-[0.18em] font-mono font-bold drop-shadow">
              •••• •••• •••• 4291
            </p>

            {/* Footer */}
            <div className="relative z-10 mt-3 flex items-end justify-between">
              <div>
                <p className="text-[9px] uppercase tracking-widest text-white/50">{t('login.card_holder')}</p>
                <p className="text-white text-sm font-bold tracking-wide">YASSINE A.</p>
              </div>
              <div className="text-right">
                <p className="text-[9px] uppercase tracking-widest text-white/50">{t('login.card_expires')}</p>
                <p className="text-white text-sm font-bold tracking-wide">12/29</p>
              </div>
              <p className="font-display font-extrabold italic text-white/90 text-lg tracking-tight">
                BH<span className="text-gold-light">·</span>VISA
              </p>
            </div>
          </motion.div>

          {/* Card backdrop ghost */}
          <div className="absolute -z-10 inset-0 rounded-3xl bg-gradient-to-br from-deep-blue/40 to-primary/30 blur-2xl scale-110" />
        </motion.div>

      </motion.div>

      {/* ═══════════════════════════════ Right panel — form */}
      <div className="flex-1 flex items-center justify-center px-6 py-12 bg-gradient-hero relative">
        {/* Subtle decorative dots */}
        <div className="absolute top-10 right-10 w-32 h-32 rounded-full opacity-[0.08] bg-primary blur-3xl" />
        <div className="absolute bottom-10 left-10 w-40 h-40 rounded-full opacity-[0.08] bg-deep-blue blur-3xl" />

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1, duration: 0.6 }}
          className="w-full max-w-md relative"
        >
          {/* Mobile logo */}
          <div className="lg:hidden text-center mb-8">
            <div className="inline-flex items-center gap-3 mb-2">
              <div className="w-12 h-12 rounded-2xl bg-white shadow-glow-red flex items-center justify-center">
                <img src="/logo.png" alt="BH BANK" className="w-10 h-10 object-contain" />
              </div>
              <span className="text-2xl font-display font-extrabold text-deep-blue tracking-tight">
                BH <span className="text-primary">BANK</span>
              </span>
            </div>
            <p className="text-slate-500 text-xs uppercase tracking-[0.22em] mt-1">
              {t('login.personal_space')}
            </p>
          </div>

          <div className="glass rounded-3xl p-8 sm:p-10 relative overflow-hidden">
            {/* Corner accents */}
            <div className="absolute -top-16 -right-16 w-44 h-44 rounded-full opacity-20"
                 style={{ background: 'radial-gradient(circle, #E3001B 0%, transparent 70%)' }} />
            <div className="absolute -bottom-20 -left-12 w-40 h-40 rounded-full opacity-15"
                 style={{ background: 'radial-gradient(circle, #D97706 0%, transparent 70%)' }} />

            <div className="relative mb-7">
              <h2 className="text-3xl font-display font-extrabold text-deep-blue tracking-tight">
                {t('login.form_title')}
              </h2>
              <div className="divider-brand mt-3" />
              <p className="text-slate-500 text-sm mt-3 leading-relaxed">
                {t('login.form_subtitle')}
              </p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5 relative">
              {/* Email */}
              <motion.div
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                <label className="form-label">{t('login.email_label')}</label>
                <div className="input-icon-left">
                  <Mail size={18} />
                  <input
                    {...register('email')}
                    type="email"
                    className="input-field"
                    placeholder={t('login.email_placeholder')}
                    autoComplete="email"
                  />
                </div>
                {errors.email && <p className="form-error">{errors.email.message}</p>}
              </motion.div>

              {/* Password */}
              <motion.div
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.28 }}
              >
                <div className="flex items-center justify-between">
                  <label className="form-label">{t('login.password_label')}</label>
                  <button
                    type="button"
                    onClick={openForgot}
                    className="text-[11px] text-primary font-semibold hover:underline focus:outline-none"
                  >
                    {t('login.forgot_password')}
                  </button>
                </div>
                <div className="input-icon-left">
                  <Lock size={18} />
                  <input
                    {...register('password')}
                    type={showPwd ? 'text' : 'password'}
                    className="input-field pr-12"
                    placeholder="••••••••"
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPwd(!showPwd)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-deep-blue p-1.5 rounded-md transition-colors"
                    aria-label={showPwd ? t('login.hide_password') : t('login.show_password')}
                  >
                    {showPwd ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                {errors.password && <p className="form-error">{errors.password.message}</p>}
              </motion.div>

              {/* Error */}
              <AnimatePresence>
                {error && (
                  <motion.div
                    initial={{ opacity: 0, y: -6 }}
                    animate={{ opacity: 1, y: 0, x: [0, -4, 4, -3, 3, 0] }}
                    exit={{ opacity: 0 }}
                    className="bg-primary-50 border border-primary-200 text-primary-700 text-sm p-3.5 rounded-xl flex items-start gap-2"
                  >
                    <Lock size={16} className="flex-shrink-0 mt-0.5" />
                    <span>{error}</span>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Submit */}
              <motion.button
                type="submit"
                disabled={loading}
                whileTap={{ scale: 0.98 }}
                className="btn-primary w-full mt-2 py-3.5 text-base"
              >
                {loading ? (
                  <>
                    <Loader2 size={18} className="animate-spin" />
                    {t('login.submitting')}
                  </>
                ) : (
                  <>
                    {t('login.submit')}
                    <ArrowRight size={18} />
                  </>
                )}
              </motion.button>

              <p className="text-center text-xs text-slate-500 pt-2">
                {t('login.support')}{' '}
                <button 
                  onClick={(e) => {
                    e.preventDefault();
                    window.location.href = 'mailto:atallahyacin2003@gmail.com?subject=Problème de connexion';
                  }}
                  className="text-deep-blue font-semibold hover:text-primary link-underline"
                >
                  {t('login.support_link')}
                </button>
              </p>
            </form>
          </div>
        </motion.div>
      </div>

      {/* Locked modal */}
      <AnimatePresence>
        {locked && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-deep-blue-dark/60 backdrop-blur-md px-4"
          >
            <motion.div
              initial={{ scale: 0.92, y: 12 }}
              animate={{ scale: 1, y: 0 }}
              transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
              className="bg-white rounded-3xl p-8 max-w-sm w-full text-center shadow-premium"
            >
              <div className="w-16 h-16 mx-auto rounded-2xl bg-primary-50 flex items-center justify-center mb-5">
                <Lock size={28} className="text-primary" />
              </div>
              <h3 className="text-xl font-display font-bold text-deep-blue mb-2">{t('login.locked_title')}</h3>
              <p className="text-slate-500 text-sm mb-6 leading-relaxed">
                {t('login.locked_message')}
              </p>
              <button onClick={() => setLocked(false)} className="btn-primary w-full">
                {t('login.locked_ok')}
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Forgot password modal */}
      <AnimatePresence>
        {forgotOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-deep-blue-dark/60 backdrop-blur-md px-4"
            onClick={(e) => { if (e.target === e.currentTarget) closeForgot() }}
          >
            <motion.div
              initial={{ scale: 0.92, y: 12 }}
              animate={{ scale: 1, y: 0 }}
              exit={{ scale: 0.92, y: 12, opacity: 0 }}
              transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
              className="bg-white rounded-3xl p-8 max-w-sm w-full shadow-premium relative overflow-hidden"
            >
              {/* decorative accent */}
              <div className="absolute -top-10 -right-10 w-32 h-32 rounded-full opacity-10"
                   style={{ background: 'radial-gradient(circle, #C8102E 0%, transparent 70%)' }} />

              {forgotSuccess ? (
                <div className="text-center">
                  <div className="w-16 h-16 mx-auto rounded-2xl bg-green-50 flex items-center justify-center mb-5">
                    <CheckCircle size={30} className="text-green-500" />
                  </div>
                  <h3 className="text-xl font-display font-bold text-deep-blue mb-3">
                    Email envoyé !
                  </h3>
                  <p className="text-slate-500 text-sm leading-relaxed mb-6">
                    {forgotSuccessMessage}
                  </p>
                  <button onClick={closeForgot} className="btn-primary w-full">
                    {t('login.locked_ok')}
                  </button>
                </div>
              ) : (
                <>
                  <div className="w-14 h-14 rounded-2xl bg-primary-50 flex items-center justify-center mb-5">
                    <Mail size={24} className="text-primary" />
                  </div>
                  <h3 className="text-xl font-display font-bold text-deep-blue mb-1">
                    {t('login.forgot_modal_title')}
                  </h3>
                  <p className="text-slate-500 text-sm mb-6 leading-relaxed">
                    {t('login.forgot_modal_subtitle')}
                  </p>

                  <form onSubmit={handleForgotSubmit} className="space-y-4">
                    <div>
                      <label className="form-label">{t('login.email_label')}</label>
                      <div className="input-icon-left">
                        <Mail size={18} />
                        <input
                          type="email"
                          value={forgotEmail}
                          onChange={(e) => setForgotEmail(e.target.value)}
                          className="input-field"
                          placeholder={t('login.forgot_email_placeholder')}
                          autoComplete="email"
                          required
                          disabled={forgotLoading}
                        />
                      </div>
                    </div>

                    <AnimatePresence>
                      {forgotError && (
                        <motion.div
                          initial={{ opacity: 0, y: -4 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0 }}
                          className="flex items-start gap-2 bg-primary-50 border border-primary-200 text-primary-700 text-sm p-3 rounded-xl"
                        >
                          <XCircle size={16} className="flex-shrink-0 mt-0.5" />
                          <span>{forgotError}</span>
                        </motion.div>
                      )}
                    </AnimatePresence>

                    <div className="flex gap-3 pt-1">
                      <button
                        type="button"
                        onClick={closeForgot}
                        disabled={forgotLoading}
                        className="flex-1 px-4 py-2.5 rounded-xl border border-slate-200 text-slate-600 text-sm font-semibold hover:bg-slate-50 transition-colors"
                      >
                        {t('common.cancel')}
                      </button>
                      <motion.button
                        type="submit"
                        disabled={forgotLoading || !forgotEmail.trim()}
                        whileTap={{ scale: 0.97 }}
                        className="flex-1 btn-primary py-2.5 text-sm"
                      >
                        {forgotLoading ? (
                          <>
                            <Loader2 size={16} className="animate-spin" />
                            {t('login.forgot_submitting')}
                          </>
                        ) : (
                          t('login.forgot_submit')
                        )}
                      </motion.button>
                    </div>
                  </form>
                </>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
