import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Lock, Eye, EyeOff, Loader2, ShieldCheck, AlertCircle, CheckCircle2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { authApi } from '../../api/auth'
import { useAuthStore } from '../../store/authStore'

const schema = z
  .object({
    current_password: z.string().min(1, 'Mot de passe actuel requis'),
    new_password: z
      .string()
      .min(8, 'Minimum 8 caractères')
      .regex(/[A-Z]/, 'Au moins une lettre majuscule')
      .regex(/[0-9]/, 'Au moins un chiffre'),
    confirm_password: z.string().min(1, 'Confirmation requise'),
  })
  .refine((d) => d.new_password === d.confirm_password, {
    message: 'Les mots de passe ne correspondent pas',
    path: ['confirm_password'],
  })

type FormData = z.infer<typeof schema>

interface PasswordStrength {
  score: number
  label: string
  color: string
}

function getPasswordStrength(password: string, t: (key: string) => string): PasswordStrength {
  let score = 0
  if (password.length >= 8) score++
  if (password.length >= 12) score++
  if (/[A-Z]/.test(password)) score++
  if (/[0-9]/.test(password)) score++
  if (/[^A-Za-z0-9]/.test(password)) score++

  if (score <= 1) return { score, label: t('change_password.strength_very_weak'), color: 'bg-red-500' }
  if (score === 2) return { score, label: t('change_password.strength_weak'), color: 'bg-orange-400' }
  if (score === 3) return { score, label: t('change_password.strength_medium'), color: 'bg-yellow-400' }
  if (score === 4) return { score, label: t('change_password.strength_strong'), color: 'bg-green-500' }
  return { score, label: t('change_password.strength_very_strong'), color: 'bg-emerald-500' }
}

export default function ChangePasswordPage() {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
    const { user, setMustChangePassword, login } = useAuthStore()
  const [showCurrent, setShowCurrent] = useState(false)
  const [showNew, setShowNew] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  const {
    register,
    handleSubmit,
    watch,
    formState: { errors },
  } = useForm<FormData>({ resolver: zodResolver(schema) })

  const newPassword = watch('new_password', '')
  const strength = newPassword.length > 0 ? getPasswordStrength(newPassword, t) : null

  async function onSubmit(data: FormData) {
    setLoading(true)
    setError('')
    try {
      const res = await authApi.changePassword(data.current_password, data.new_password, data.confirm_password)
      // Mettre à jour les tokens avec must_change_password=false
      if (res.data?.access && res.data?.refresh) {
        login(res.data.access, res.data.refresh)
      } else {
        setMustChangePassword(false)
      }
      setSuccess(true)
      setTimeout(() => {
          if (user?.role === 'admin') navigate('/admin/dashboard')
          else if (user?.role === 'advisor') navigate('/advisor/portfolio')
          else navigate('/client/dashboard')
      }, 1800)
    } catch (err: unknown) {
      const e = err as { response?: { data?: { detail?: string; old_password?: string; new_password?: string } } }
      const msg =
        e?.response?.data?.old_password ||
        e?.response?.data?.new_password ||
        e?.response?.data?.detail ||
        t('change_password.err_incorrect')
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  if (!user) {
      navigate('/login')
    return null
  }

  return (
    <div
      className="min-h-screen flex items-center justify-center relative overflow-hidden"
      style={{ background: 'linear-gradient(135deg, #1E3A5F 0%, #111827 55%, #8B0015 100%)' }}
    >
      {/* Animated background blobs */}
      <motion.div
        animate={{ scale: [1, 1.25, 1], rotate: [0, 12, 0] }}
        transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut' }}
        className="absolute top-12 right-20 w-72 h-72 rounded-full pointer-events-none"
        style={{
          background: 'radial-gradient(circle, rgba(212,175,55,0.15), transparent 70%)',
        }}
      />
      <motion.div
        animate={{ scale: [1.2, 1, 1.2], rotate: [-8, 0, -8] }}
        transition={{ duration: 13, repeat: Infinity, ease: 'easeInOut' }}
        className="absolute bottom-12 left-16 w-80 h-80 rounded-full pointer-events-none"
        style={{
          background: 'radial-gradient(circle, rgba(200,16,46,0.12), transparent 70%)',
        }}
      />

      <motion.div
        initial={{ opacity: 0, y: 28 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
        className="w-full max-w-md mx-4 relative z-10"
      >
        {/* Logo */}
        <div className="text-center mb-6">
          <motion.div
            animate={{ y: [0, -7, 0] }}
            transition={{ duration: 4, repeat: Infinity, ease: 'easeInOut' }}
          >
            <div className="w-16 h-16 mx-auto rounded-2xl bg-gradient-to-br from-primary to-primary-dark flex items-center justify-center mb-3 shadow-glow-red">
              <ShieldCheck size={28} className="text-white" />
            </div>
          </motion.div>
          <h1 className="text-2xl font-black text-white">
            Bank<span className="text-gold">Reco</span>
          </h1>
          <p className="text-white/50 text-sm mt-1">{t('change_password.page_subtitle')}</p>
        </div>

        {/* Card */}
        <div className="glass rounded-3xl p-8 shadow-premium">
          <div className="mb-5">
            <h2 className="text-xl font-bold text-deep-blue">{t('change_password.title')}</h2>
            <div className="w-10 h-1 bg-gradient-to-r from-primary to-gold mt-2 rounded-full" />
            <p className="text-gray-500 text-sm mt-2">
              {t('change_password.subtitle')}
            </p>
          </div>

          {/* Success state */}
          <AnimatePresence>
            {success && (
              <motion.div
                initial={{ opacity: 0, scale: 0.92 }}
                animate={{ opacity: 1, scale: 1 }}
                className="bg-green-50 border border-green-200 rounded-2xl p-5 text-center"
              >
                <motion.div
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: 'spring', stiffness: 260, damping: 20, delay: 0.1 }}
                >
                  <CheckCircle2 size={36} className="text-green-500 mx-auto mb-2" />
                </motion.div>
                <p className="text-green-700 font-semibold">{t('change_password.success_title')}</p>
                <p className="text-green-600 text-sm mt-1">{t('change_password.success_subtitle')}</p>
                <div className="mt-3 h-1 bg-green-100 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: '0%' }}
                    animate={{ width: '100%' }}
                    transition={{ duration: 1.8, ease: 'linear' }}
                    className="h-full bg-green-500 rounded-full"
                  />
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {!success && (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
              {/* Current password */}
              <div>
                <label className="block text-sm font-medium text-deep-blue mb-1">
                  {t('change_password.field_current')}
                </label>
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input
                    {...register('current_password')}
                    type={showCurrent ? 'text' : 'password'}
                    className="input-field pl-10 pr-10"
                    placeholder={t('change_password.field_current_ph')}
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowCurrent((v) => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                    tabIndex={-1}
                  >
                    {showCurrent ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                {errors.current_password && (
                  <p className="text-primary text-xs mt-1">{errors.current_password.message}</p>
                )}
              </div>

              {/* New password */}
              <div>
                <label className="block text-sm font-medium text-deep-blue mb-1">
                  {t('change_password.field_new')}
                </label>
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input
                    {...register('new_password')}
                    type={showNew ? 'text' : 'password'}
                    className="input-field pl-10 pr-10"
                    placeholder={t('change_password.field_new_ph')}
                    autoComplete="new-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowNew((v) => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                    tabIndex={-1}
                  >
                    {showNew ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>

                {/* Strength meter */}
                {strength && (
                  <div className="mt-2">
                    <div className="flex gap-1">
                      {[1, 2, 3, 4, 5].map((i) => (
                        <motion.div
                          key={i}
                          initial={{ scaleX: 0 }}
                          animate={{ scaleX: 1 }}
                          className={`h-1 flex-1 rounded-full transition-all duration-400 origin-left ${
                            i <= strength.score ? strength.color : 'bg-gray-200'
                          }`}
                        />
                      ))}
                    </div>
                    <p className="text-xs mt-1 text-gray-500 font-medium">{strength.label}</p>
                  </div>
                )}
                {errors.new_password && (
                  <p className="text-primary text-xs mt-1">{errors.new_password.message}</p>
                )}
              </div>

              {/* Confirm password */}
              <div>
                <label className="block text-sm font-medium text-deep-blue mb-1">
                  {t('change_password.field_confirm')}
                </label>
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input
                    {...register('confirm_password')}
                    type={showConfirm ? 'text' : 'password'}
                    className="input-field pl-10 pr-10"
                    placeholder={t('change_password.field_confirm_ph')}
                    autoComplete="new-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirm((v) => !v)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600 transition-colors"
                    tabIndex={-1}
                  >
                    {showConfirm ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                {errors.confirm_password && (
                  <p className="text-primary text-xs mt-1">{errors.confirm_password.message}</p>
                )}
              </div>

              {/* Error message */}
              <AnimatePresence>
                {error && (
                  <motion.div
                    initial={{ opacity: 0, x: -6 }}
                    animate={{ opacity: 1, x: [0, -5, 5, -5, 5, 0] }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.4 }}
                    className="bg-red-50 border border-red-200 text-primary text-sm p-3 rounded-xl flex items-start gap-2"
                  >
                    <AlertCircle size={16} className="flex-shrink-0 mt-0.5" />
                    <span>{error}</span>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Requirements hint */}
              <div className="bg-blue-50 border border-blue-100 rounded-xl p-3 text-xs text-blue-700 space-y-1">
                <p className="font-semibold text-blue-800 mb-1">{t('change_password.req_title')}</p>
                <p className={newPassword.length >= 8 ? 'text-green-600' : ''}>
                  {newPassword.length >= 8 ? '✓' : '•'} {t('change_password.req_length')}
                </p>
                <p className={/[A-Z]/.test(newPassword) ? 'text-green-600' : ''}>
                  {/[A-Z]/.test(newPassword) ? '✓' : '•'} {t('change_password.req_uppercase')}
                </p>
                <p className={/[0-9]/.test(newPassword) ? 'text-green-600' : ''}>
                  {/[0-9]/.test(newPassword) ? '✓' : '•'} {t('change_password.req_digit')}
                </p>
              </div>

              {/* Submit */}
              <motion.button
                type="submit"
                disabled={loading}
                whileTap={{ scale: 0.97 }}
                className="w-full btn-primary flex items-center justify-center gap-2 mt-1"
              >
                {loading ? (
                  <Loader2 size={18} className="animate-spin" />
                ) : (
                  <ShieldCheck size={18} />
                )}
                {loading ? t('change_password.btn_updating') : t('change_password.btn_update')}
              </motion.button>
            </form>
          )}
        </div>

        {/* Connected user info */}
        <p className="text-center text-white/35 text-xs mt-4">
          {t('change_password.logged_as', { username: user.username })}
        </p>
      </motion.div>
    </div>
  )
}
