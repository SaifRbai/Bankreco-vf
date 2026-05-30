import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import {
  Mail, Lock, Loader2, Eye, EyeOff, ShieldCheck, Sparkles, BarChart3, ArrowRight, Wifi,
} from 'lucide-react'
import { authApi } from '../../api/auth'
import { useAuthStore } from '../../store/authStore'

const schema = z.object({
  email: z.string().email('Email invalide').min(1, 'Email requis'),
  password: z.string().min(1, 'Mot de passe requis'),
})
type FormData = z.infer<typeof schema>

const features = [
  { icon: Sparkles,    label: 'Recommandations personnalisées par IA' },
  { icon: BarChart3,   label: 'Analyse complète de votre profil financier' },
  { icon: ShieldCheck, label: 'Sécurité bancaire de niveau entreprise' },
]

export default function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const [showPwd, setShowPwd] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [locked, setLocked] = useState(false)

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
      const e = err as { response?: { status?: number } }
      if (e?.response?.status === 403) setLocked(true)
      else setError('Identifiants invalides. Vérifiez votre email et mot de passe.')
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
                Banque ·BH · Tunisie
              </p>
            </div>
          </motion.div>
          <a
            href="https://www.bhbank.tn/"
            target="_blank"
            rel="noopener noreferrer"
            className="text-white/60 hover:text-white text-xs font-medium link-underline"
          >
            bhbank.tn ↗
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
                Espace personnel sécurisé
              </span>
            </span>
            <h1 className="mt-6 text-5xl xl:text-6xl font-display font-extrabold text-white leading-[1.04] text-balance">
              Votre conseiller<br />
              bancaire <span className="relative inline-block">
                <span className="bg-gradient-to-r from-primary-300 via-primary to-gold bg-clip-text text-transparent">intelligent</span>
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
              Découvrez les produits BH Bank qui correspondent vraiment à votre profil
              grâce à notre moteur de recommandation alimenté par l'IA.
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
                { v: '20+', l: 'produits' },
                { v: '6',   l: 'segments IA' },
                { v: '99%', l: 'satisfaction' },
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
                <p className="text-[9px] uppercase tracking-widest text-white/50">Titulaire</p>
                <p className="text-white text-sm font-bold tracking-wide">YASSINE A.</p>
              </div>
              <div className="text-right">
                <p className="text-[9px] uppercase tracking-widest text-white/50">Expire</p>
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
              Espace personnel
            </p>
          </div>

          <div className="glass rounded-3xl p-8 sm:p-10 relative overflow-hidden">
            {/* Corner accents */}
            <div className="absolute -top-16 -right-16 w-44 h-44 rounded-full opacity-20"
                 style={{ background: 'radial-gradient(circle, #C8102E 0%, transparent 70%)' }} />
            <div className="absolute -bottom-20 -left-12 w-40 h-40 rounded-full opacity-15"
                 style={{ background: 'radial-gradient(circle, #C9A24B 0%, transparent 70%)' }} />

            <div className="relative mb-7">
              <h2 className="text-3xl font-display font-extrabold text-deep-blue tracking-tight">
                Bon retour 👋
              </h2>
              <div className="divider-brand mt-3" />
              <p className="text-slate-500 text-sm mt-3 leading-relaxed">
                Connectez-vous pour accéder à vos recommandations personnalisées.
              </p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5 relative">
              {/* Email */}
              <motion.div
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                <label className="form-label">Adresse email</label>
                <div className="input-icon-left">
                  <Mail size={18} />
                  <input
                    {...register('email')}
                    type="email"
                    className="input-field"
                    placeholder="votre@email.com"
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
                  <label className="form-label">Mot de passe</label>
                  <a href="#" className="text-[11px] text-primary font-semibold hover:underline">
                    Oublié ?
                  </a>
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
                    aria-label={showPwd ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}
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
                    Connexion en cours…
                  </>
                ) : (
                  <>
                    Se connecter
                    <ArrowRight size={18} />
                  </>
                )}
              </motion.button>

              <p className="text-center text-xs text-slate-500 pt-2">
                Problème de connexion ?{' '}
                <a href="#" className="text-deep-blue font-semibold hover:text-primary link-underline">
                  Contacter le support
                </a>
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
              <h3 className="text-xl font-display font-bold text-deep-blue mb-2">Compte bloqué</h3>
              <p className="text-slate-500 text-sm mb-6 leading-relaxed">
                Trop de tentatives échouées. Pour votre sécurité, votre compte a été
                temporairement verrouillé. Veuillez contacter votre administrateur BH BANK.
              </p>
              <button onClick={() => setLocked(false)} className="btn-primary w-full">
                J'ai compris
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
