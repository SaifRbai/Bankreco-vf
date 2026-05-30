import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { UserPlus, ArrowLeft, CheckCircle, RotateCcw } from 'lucide-react'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'

const baseSchema = z.object({
  username: z.string().min(3, 'Min 3 caractères').max(50),
  email: z.string().email('Email invalide'),
  role: z.enum(['client', 'advisor', 'admin']),
  telephone: z.string().optional(),
  date_naissance: z.string().optional(),
  situation_familiale: z.enum(['single', 'married', 'divorced', 'widowed']).optional(),
  situation_pro: z.enum(['employed', 'self_employed', 'unemployed', 'retired', 'student']).optional(),
  revenus_net: z.coerce.number().positive().optional().or(z.literal('')),
  nb_enfants: z.coerce.number().min(0).optional().or(z.literal('')),
  matricule: z.string().optional(),
  branch: z.string().optional(),
})

type FormData = z.infer<typeof baseSchema>

interface SuccessState {
  email: string
  username: string
}

export default function CreateUserPage() {
  const navigate = useNavigate()
  const { push } = useToastStore()
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState<SuccessState | null>(null)

  const { register, handleSubmit, watch, reset, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(baseSchema),
    defaultValues: { role: 'client' },
  })

  const role = watch('role')

  async function onSubmit(data: FormData) {
    setSubmitting(true)
    try {
      const payload: Record<string, unknown> = {
        username: data.username,
        email: data.email,
        role: data.role,
      }
      if (data.telephone) payload.telephone = data.telephone

      if (data.role === 'client') {
        if (data.date_naissance) payload.date_naissance = data.date_naissance
        if (data.situation_familiale) payload.situation_familiale = data.situation_familiale
        if (data.situation_pro) payload.situation_pro = data.situation_pro
        if (data.revenus_net !== '' && data.revenus_net !== undefined) payload.revenus_net = data.revenus_net
        if (data.nb_enfants !== '' && data.nb_enfants !== undefined) payload.nb_enfants = data.nb_enfants
      }

      if (data.role === 'advisor') {
        if (!data.matricule) { push('Matricule requis pour un conseiller', 'error'); setSubmitting(false); return }
        if (!data.branch) { push('Agence requise pour un conseiller', 'error'); setSubmitting(false); return }
        payload.matricule = data.matricule
        payload.branch = data.branch
      }

      await adminApi.createUser(payload)
      setSuccess({ email: data.email, username: data.username })
    } catch (err: any) {
      const msg = err?.response?.data?.detail ?? err?.response?.data?.email?.[0] ?? 'Erreur lors de la création'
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
              <h2 className="text-xl font-bold text-deep-blue">Utilisateur créé !</h2>
              <p className="text-sm text-gray-500 mt-2">
                Un email avec le mot de passe temporaire a été envoyé à{' '}
                <span className="font-semibold text-elegant-black">{success.email}</span>
              </p>
            </div>
            <div className="flex flex-col gap-3 pt-2">
              <button
                onClick={() => { setSuccess(null); reset() }}
                className="w-full flex items-center justify-center gap-2 btn-outline py-2.5 text-sm"
              >
                <RotateCcw size={15} /> Créer un autre utilisateur
              </button>
              <button
                onClick={() => navigate('/admin/users')}
                className="w-full btn-primary py-2.5 text-sm"
              >
                Retour à la liste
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
            <ArrowLeft size={16} /> Retour à la liste
          </button>

          <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-deep-blue to-primary flex items-center justify-center">
                <UserPlus size={20} className="text-white" />
              </div>
              <div>
                <h1 className="text-lg font-bold text-deep-blue">Créer un utilisateur</h1>
                <p className="text-xs text-gray-500">Un email avec les identifiants sera envoyé</p>
              </div>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">

              {/* Champs communs */}
              <div className="grid grid-cols-2 gap-4">
                <div className="col-span-2 sm:col-span-1">
                  <label className="form-label">Nom d'utilisateur *</label>
                  <input {...register('username')} className="form-input" placeholder="ex: john_doe" />
                  {errors.username && <p className="form-error">{errors.username.message}</p>}
                </div>
                <div className="col-span-2 sm:col-span-1">
                  <label className="form-label">Email *</label>
                  <input type="email" {...register('email')} className="form-input" placeholder="john@bankreco.dz" />
                  {errors.email && <p className="form-error">{errors.email.message}</p>}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="form-label">Rôle *</label>
                  <select {...register('role')} className="form-input">
                    <option value="client">Client</option>
                    <option value="advisor">Conseiller</option>
                    <option value="admin">Administrateur</option>
                  </select>
                </div>
                <div>
                  <label className="form-label">Téléphone</label>
                  <input {...register('telephone')} className="form-input" placeholder="0555 123 456" />
                </div>
              </div>

              {/* Champs conditionnels selon le rôle */}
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
                      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Informations client</p>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="form-label">Date de naissance</label>
                          <input type="date" {...register('date_naissance')} className="form-input" />
                        </div>
                        <div>
                          <label className="form-label">Nombre d'enfants</label>
                          <input type="number" min={0} {...register('nb_enfants')} className="form-input" placeholder="0" />
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="form-label">Situation familiale</label>
                          <select {...register('situation_familiale')} className="form-input">
                            <option value="">Sélectionner...</option>
                            <option value="single">Célibataire</option>
                            <option value="married">Marié(e)</option>
                            <option value="divorced">Divorcé(e)</option>
                            <option value="widowed">Veuf/Veuve</option>
                          </select>
                        </div>
                        <div>
                          <label className="form-label">Situation professionnelle</label>
                          <select {...register('situation_pro')} className="form-input">
                            <option value="">Sélectionner...</option>
                            <option value="employed">Salarié</option>
                            <option value="self_employed">Indépendant</option>
                            <option value="unemployed">Sans emploi</option>
                            <option value="retired">Retraité</option>
                            <option value="student">Étudiant</option>
                          </select>
                        </div>
                      </div>
                      <div>
                        <label className="form-label">Revenus nets mensuels (DT)</label>
                        <input type="number" min={0} {...register('revenus_net')} className="form-input" placeholder="ex: 85000" />
                      </div>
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
                      <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">Informations conseiller</p>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="form-label">Matricule *</label>
                          <input {...register('matricule')} className="form-input" placeholder="ADV001" />
                          {errors.matricule && <p className="form-error">{errors.matricule.message}</p>}
                        </div>
                        <div>
                          <label className="form-label">Agence *</label>
                          <input {...register('branch')} className="form-input" placeholder="Alger Centre" />
                          {errors.branch && <p className="form-error">{errors.branch.message}</p>}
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
                  Annuler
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
                      Création...
                    </span>
                  ) : 'Créer l\'utilisateur'}
                </button>
              </div>
            </form>
          </div>
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
