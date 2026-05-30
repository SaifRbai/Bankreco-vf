import { useState } from 'react'
import type { ReactNode } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { ChevronLeft, ChevronRight, Loader2 } from 'lucide-react'

export interface WizardStep {
  /** Titre affiché dans l'en-tête de l'étape et le récapitulatif de progression. */
  title: string
  /** Contenu de l'étape (champs de formulaire, etc.). */
  content: ReactNode
}

interface StepWizardProps {
  /** Liste ordonnée des étapes à afficher. */
  steps: WizardStep[]
  /**
   * Validation de l'étape courante avant de passer à la suivante.
   * Reçoit l'index (base 0) de l'étape ; renvoyer `false` annule la navigation.
   */
  onValidateStep?: (stepIndex: number) => boolean | Promise<boolean>
  /** Appelé après validation de la dernière étape. */
  onComplete: () => void
  /** Affiche un état de chargement sur le bouton final et désactive la navigation. */
  submitting?: boolean
  /** Libellé du bouton de la dernière étape (défaut : « Soumettre »). */
  completeLabel?: string
  /** Libellé affiché à la place du bouton final pendant la soumission. */
  submittingLabel?: string
}

const slideVariants = {
  enter: (d: number) => ({ x: d > 0 ? 80 : -80, opacity: 0 }),
  center: { x: 0, opacity: 1 },
  exit: (d: number) => ({ x: d > 0 ? -80 : 80, opacity: 0 }),
}

/**
 * Assistant multi-étapes générique : barre de progression, animation de
 * transition entre étapes et boutons de navigation (Précédent / Suivant /
 * bouton final). La gestion de l'état du formulaire reste à la charge du
 * composant parent via les callbacks `onValidateStep` et `onComplete`.
 */
export default function StepWizard({
  steps,
  onValidateStep,
  onComplete,
  submitting = false,
  completeLabel = 'Soumettre',
  submittingLabel = 'Traitement en cours...',
}: StepWizardProps) {
  const [index, setIndex] = useState(0)
  const [direction, setDirection] = useState(1)

  const total = steps.length
  const isFirst = index === 0
  const isLast = index === total - 1
  const current = steps[index]

  async function goNext() {
    if (submitting) return
    if (onValidateStep) {
      const valid = await onValidateStep(index)
      if (!valid) return
    }
    if (isLast) {
      onComplete()
      return
    }
    setDirection(1)
    setIndex((i) => Math.min(total - 1, i + 1))
  }

  function goPrev() {
    if (submitting) return
    setDirection(-1)
    setIndex((i) => Math.max(0, i - 1))
  }

  return (
    <div>
      {/* Progression */}
      <div className="mb-6">
        <div className="flex items-center gap-1.5 mb-3">
          {steps.map((_, i) => (
            <div
              key={i}
              className={`h-1.5 flex-1 rounded-full transition-all duration-300 ${i <= index ? 'bg-primary' : 'bg-modern-gray'}`}
            />
          ))}
        </div>
        <div className="flex items-center justify-between text-xs text-gray-500">
          <span>Étape {index + 1} sur {total}</span>
          <span className="font-semibold text-deep-blue">{current.title}</span>
        </div>
      </div>

      {/* Contenu animé de l'étape courante */}
      <div className="overflow-hidden">
        <AnimatePresence mode="wait" custom={direction}>
          <motion.div
            key={index}
            custom={direction}
            variants={slideVariants}
            initial="enter"
            animate="center"
            exit="exit"
            transition={{ duration: 0.25, ease: 'easeInOut' }}
          >
            <div className="bg-white rounded-2xl shadow-lg border border-modern-gray p-6 space-y-5">
              <h2 className="text-lg font-bold text-deep-blue">{current.title}</h2>
              {current.content}
            </div>
          </motion.div>
        </AnimatePresence>
      </div>

      {/* Navigation */}
      <div className="flex gap-3 mt-5">
        {!isFirst && (
          <button
            type="button"
            onClick={goPrev}
            disabled={submitting}
            className="flex items-center gap-1 px-4 py-2.5 rounded-xl border border-modern-gray bg-white text-gray-600 hover:bg-surface text-sm font-medium transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
          >
            <ChevronLeft size={16} /> Précédent
          </button>
        )}
        <button
          type="button"
          onClick={goNext}
          disabled={submitting}
          className="flex-1 flex items-center justify-center gap-1 btn-primary py-2.5 text-sm disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {isLast ? (
            submitting ? (
              <span className="flex items-center justify-center gap-2">
                <Loader2 size={16} className="animate-spin" /> {submittingLabel}
              </span>
            ) : (
              completeLabel
            )
          ) : (
            <>
              Suivant <ChevronRight size={16} />
            </>
          )}
        </button>
      </div>
    </div>
  )
}
