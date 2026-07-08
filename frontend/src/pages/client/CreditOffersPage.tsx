import { useEffect, useRef, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Star, ChevronDown, ChevronUp, X, CreditCard,
  TrendingUp, Clock, Percent, Calculator, Send, CheckCircle, Sparkles,
  GitCompare, Plus, Minus,
} from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import { useToastStore } from '../../components/Toast'
import { creditsApi, type CreditOffer } from '../../api/credits'

// ── helpers ──────────────────────────────────────────────────────────────────

function badgeStyle(score: number) {
  if (score >= 80) return 'bg-green-100 text-green-700 border border-green-200'
  if (score >= 50) return 'bg-amber-100 text-amber-700 border border-amber-200'
  if (score >= 20) return 'bg-indigo-100 text-indigo-800 border border-indigo-200'
  return 'bg-gray-100 text-gray-500 border border-gray-200'
}

function fmt(n: number) {
  return new Intl.NumberFormat('fr-TN', { minimumFractionDigits: 0, maximumFractionDigits: 0 }).format(n)
}

function fmtDec(n: number) {
  return new Intl.NumberFormat('fr-TN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(n)
}

function calcMonthly(amount: number, rate: number, months: number): number {
  const r = rate / 100 / 12
  if (r === 0) return amount / months
  return (amount * r) / (1 - Math.pow(1 + r, -months))
}

const NEEDS = [
  { value: '', label: 'Tous les besoins' },
  { value: 'investissement', label: 'Investissement' },
  { value: 'trésorerie', label: 'Trésorerie' },
  { value: 'équipement', label: 'Équipement' },
  { value: 'immobilier', label: 'Immobilier' },
  { value: 'export', label: 'Export' },
]

// ── SimulationPanel ───────────────────────────────────────────────────────────

interface SimPanelProps {
  offer: CreditOffer
  onApply: (amount: number, duration: number) => void
}

function SimulationPanel({ offer, onApply }: SimPanelProps) {
  const [amount, setAmount] = useState(
    Math.round((Number(offer.min_amount) + Number(offer.max_amount)) / 2)
  )
  const [duration, setDuration] = useState(
    Math.round((Number(offer.min_duration_months) + Number(offer.max_duration_months)) / 2)
  )

  const monthly = calcMonthly(amount, Number(offer.interest_rate), duration)
  const total = monthly * duration
  const interest = total - amount

  return (
    <motion.div
      initial={{ opacity: 0, height: 0 }}
      animate={{ opacity: 1, height: 'auto' }}
      exit={{ opacity: 0, height: 0 }}
      transition={{ duration: 0.25 }}
      className="overflow-hidden"
    >
      <div className="border-t border-slate-100 mt-4 pt-4 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-deep-blue">
          <Calculator size={16} />
          Simulateur de mensualité
        </div>

        {/* Amount slider */}
        <div>
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>Montant demandé</span>
            <span className="font-bold text-deep-blue">{fmt(amount)} TND</span>
          </div>
          <input
            type="range"
            min={Number(offer.min_amount)}
            max={Number(offer.max_amount)}
            step={1000}
            value={amount}
            onChange={e => setAmount(Number(e.target.value))}
            className="w-full accent-deep-blue"
          />
          <div className="flex justify-between text-xs text-gray-400 mt-0.5">
            <span>{fmt(Number(offer.min_amount))} TND</span>
            <span>{fmt(Number(offer.max_amount))} TND</span>
          </div>
        </div>

        {/* Duration slider */}
        <div>
          <div className="flex justify-between text-xs text-gray-500 mb-1">
            <span>Durée</span>
            <span className="font-bold text-deep-blue">{duration} mois</span>
          </div>
          <input
            type="range"
            min={Number(offer.min_duration_months)}
            max={Number(offer.max_duration_months)}
            step={1}
            value={duration}
            onChange={e => setDuration(Number(e.target.value))}
            className="w-full accent-deep-blue"
          />
          <div className="flex justify-between text-xs text-gray-400 mt-0.5">
            <span>{Number(offer.min_duration_months)} mois</span>
            <span>{Number(offer.max_duration_months)} mois</span>
          </div>
        </div>

        {/* Results */}
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-deep-blue/5 rounded-xl p-3 text-center">
            <p className="text-xs text-gray-500 mb-1">Mensualité</p>
            <p className="font-bold text-deep-blue text-sm">{fmtDec(monthly)} TND</p>
          </div>
          <div className="bg-slate-50 rounded-xl p-3 text-center">
            <p className="text-xs text-gray-500 mb-1">Coût total</p>
            <p className="font-bold text-gray-700 text-sm">{fmtDec(total)} TND</p>
          </div>
          <div className="bg-amber-50 rounded-xl p-3 text-center">
            <p className="text-xs text-gray-500 mb-1">Intérêts</p>
            <p className="font-bold text-amber-700 text-sm">{fmtDec(interest)} TND</p>
          </div>
        </div>

        <button
          onClick={() => onApply(amount, duration)}
          className="w-full btn-primary flex items-center justify-center gap-2 text-sm"
        >
          <Send size={14} />
          Soumettre avec ces paramètres
        </button>
      </div>
    </motion.div>
  )
}

// ── ApplicationModal ──────────────────────────────────────────────────────────

interface AppModalProps {
  offer: CreditOffer
  initialAmount: number
  initialDuration: number
  onClose: () => void
  onSuccess: () => void
}

function ApplicationModal({ offer, initialAmount, initialDuration, onClose, onSuccess }: AppModalProps) {
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [done, setDone] = useState(false)
  const [error, setError] = useState('')
  const { push } = useToastStore()
  const { i18n } = useTranslation()
  const lang = i18n.language

  const getLocalized = (field: Record<string, string> | string | undefined | null) => {
    if (!field) return ''
    if (typeof field === 'string') return field
    return field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || ''
  }

  async function submit() {
    setLoading(true)
    setError('')
    try {
      await creditsApi.apply(offer.id, {
        requested_amount: initialAmount,
        requested_duration_months: initialDuration,
        message,
      })
      setDone(true)
      setTimeout(() => {
        onSuccess()
        onClose()
      }, 1800)
    } catch (err: any) {
      const errMsg = err?.response?.data?.detail || err?.response?.data?.error || err?.message || 'Erreur lors de la soumission de la demande.'
      setError(errMsg)
      push(errMsg, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40 backdrop-blur-sm" onClick={onClose} />
      <motion.div
        initial={{ scale: 0.92, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.92, opacity: 0 }}
        className="relative bg-white rounded-2xl shadow-2xl w-full max-w-md p-6 z-10"
      >
        <button onClick={onClose} className="absolute top-4 right-4 text-gray-400 hover:text-gray-600">
          <X size={20} />
        </button>

        {done ? (
          <div className="flex flex-col items-center py-8 gap-3">
            <CheckCircle size={48} className="text-green-500" />
            <p className="font-bold text-deep-blue text-lg">Demande envoyée !</p>
            <p className="text-sm text-gray-500 text-center">
              Votre demande pour <strong>{getLocalized(offer.title)}</strong> a été soumise avec succès.
            </p>
          </div>
        ) : (
          <>
            <div className="flex items-center gap-3 mb-5">
              <div className="w-10 h-10 bg-deep-blue/10 rounded-xl flex items-center justify-center">
                <CreditCard size={20} className="text-deep-blue" />
              </div>
              <div>
                <p className="font-bold text-deep-blue">{getLocalized(offer.title)}</p>
                <p className="text-xs text-gray-500">Demande de crédit</p>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 mb-5">
              <div className="bg-slate-50 rounded-xl p-3">
                <p className="text-xs text-gray-500">Montant</p>
                <p className="font-bold text-deep-blue">{fmt(initialAmount)} TND</p>
              </div>
              <div className="bg-slate-50 rounded-xl p-3">
                <p className="text-xs text-gray-500">Durée</p>
                <p className="font-bold text-deep-blue">{initialDuration} mois</p>
              </div>
            </div>

            <div className="mb-5">
              <label className="form-label">Message (optionnel)</label>
              <textarea
                value={message}
                onChange={e => setMessage(e.target.value)}
                rows={3}
                placeholder="Décrivez brièvement l'objet de votre demande..."
                className="form-input resize-none"
              />
            </div>

            {error && (
              <div className="mb-4 bg-red-50 border border-red-200 rounded-xl px-4 py-3 text-sm text-red-700">
                {error}
              </div>
            )}

            <div className="flex gap-3">
              <button onClick={onClose} className="flex-1 px-4 py-2.5 rounded-xl border border-slate-200 text-gray-600 text-sm font-medium hover:bg-slate-50 transition-colors">
                Annuler
              </button>
              <button
                onClick={submit}
                disabled={loading}
                className="flex-1 btn-primary flex items-center justify-center gap-2 text-sm"
              >
                {loading ? (
                  <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                ) : (
                  <Send size={14} />
                )}
                {loading ? 'Envoi...' : 'Soumettre'}
              </button>
            </div>
          </>
        )}
      </motion.div>
    </div>
  )
}

// ── OfferCard ─────────────────────────────────────────────────────────────────

interface OfferCardProps {
  offer: CreditOffer
  onApplied: () => void
  compareList: number[]
  onToggleCompare: (id: number) => void
}

function OfferCard({ offer, onApplied, compareList, onToggleCompare }: OfferCardProps) {
  const isSelected = compareList.includes(offer.id)
  const isDisabled = !isSelected && compareList.length >= 3
  const [simOpen, setSimOpen] = useState(false)
  const [modalOpen, setModalOpen] = useState(false)
  
  const { i18n } = useTranslation()
  const lang = i18n.language
  
  const getLocalized = (field: Record<string, string> | string | undefined | null) => {
    if (!field) return ''
    if (typeof field === 'string') return field
    return field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || ''
  }

  const [applyAmount, setApplyAmount] = useState(
    Math.round((Number(offer.min_amount) + Number(offer.max_amount)) / 2)
  )
  const [applyDuration, setApplyDuration] = useState(
    Math.round((Number(offer.min_duration_months) + Number(offer.max_duration_months)) / 2)
  )

  function openApply(amount: number, duration: number) {
    setApplyAmount(amount)
    setApplyDuration(duration)
    setSimOpen(false)
    setModalOpen(true)
  }

  return (
    <div className="glass rounded-2xl p-5 flex flex-col gap-3">
      {/* Header row */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1">
            <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${badgeStyle(offer.score)}`}>
              {offer.badge_label}
            </span>
            <span className="text-xs text-gray-400 font-medium">Score {offer.score}/100</span>
          </div>
          <h3 className="font-bold text-deep-blue text-base leading-tight">{getLocalized(offer.title)}</h3>
          <p className="text-xs text-gray-500 mt-1 italic">{offer.compatibility_reason}</p>
          {offer.score === 0 && offer.missing_reasons && offer.missing_reasons.length > 0 && (
            <div className="mt-2 text-xs text-red-600 bg-red-50 p-2 rounded-lg">
              <p className="font-semibold">Critères non remplis :</p>
              <ul className="list-disc list-inside">
                {offer.missing_reasons.map((reason, i) => <li key={i}>{reason}</li>)}
              </ul>
            </div>
          )}
        </div>
        <div className="shrink-0 text-right">
          <p className="text-xl font-black text-primary">{offer.interest_rate}%</p>
          <p className="text-xs text-gray-400">taux annuel</p>
        </div>
      </div>

      <p className="text-sm text-gray-600 leading-relaxed">{getLocalized(offer.description)}</p>

      {/* Stats row */}
      <div className="grid grid-cols-3 gap-2 text-xs">
        <div className="flex items-center gap-1.5 text-gray-600">
          <TrendingUp size={13} className="text-deep-blue shrink-0" />
          <span>{fmt(offer.min_amount)} – {fmt(offer.max_amount)} TND</span>
        </div>
        <div className="flex items-center gap-1.5 text-gray-600">
          <Clock size={13} className="text-deep-blue shrink-0" />
          <span>{offer.min_duration_months} – {offer.max_duration_months} mois</span>
        </div>
        <div className="flex items-center gap-1.5 text-gray-600">
          <Percent size={13} className="text-deep-blue shrink-0" />
          <span>{offer.interest_rate}% / an</span>
        </div>
      </div>

      {/* Sectors */}
      {offer.sectors.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {offer.sectors.map(s => (
            <span key={s.id} className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">
              {getLocalized(s.name)}
            </span>
          ))}
        </div>
      )}
...

      {/* Actions */}
      <div className="flex gap-2 mt-1">
        <button
          onClick={() => !isDisabled && onToggleCompare(offer.id)}
          disabled={isDisabled}
          title={isDisabled ? 'Maximum 3 offres comparables' : isSelected ? 'Retirer de la comparaison' : 'Ajouter à la comparaison'}
          className={`flex items-center justify-center gap-1 text-sm px-3 py-2 rounded-xl border transition-colors ${
            isSelected
              ? 'border-deep-blue bg-deep-blue text-white'
              : isDisabled
              ? 'border-gray-200 text-gray-300 cursor-not-allowed'
              : 'border-deep-blue text-deep-blue hover:bg-deep-blue hover:text-white'
          }`}
        >
          {isSelected ? <Minus size={13} /> : <Plus size={13} />}
        </button>
        <button
          onClick={() => setSimOpen(v => !v)}
          className="flex-1 flex items-center justify-center gap-1.5 text-sm px-3 py-2 rounded-xl border border-deep-blue text-deep-blue font-medium hover:bg-deep-blue hover:text-white transition-colors"
        >
          <Calculator size={14} />
          {simOpen ? 'Fermer' : 'Simuler'}
          {simOpen ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
        </button>
        <button
          onClick={() => openApply(applyAmount, applyDuration)}
          className="flex-1 btn-primary flex items-center justify-center gap-1.5 text-sm"
        >
          <Send size={14} />
          Faire une demande
        </button>
      </div>

      {/* Simulation panel */}
      <AnimatePresence>
        {simOpen && (
          <SimulationPanel offer={offer} onApply={openApply} />
        )}
      </AnimatePresence>

      {/* Application modal */}
      <AnimatePresence>
        {modalOpen && (
          <ApplicationModal
            offer={offer}
            initialAmount={applyAmount}
            initialDuration={applyDuration}
            onClose={() => setModalOpen(false)}
            onSuccess={onApplied}
          />
        )}
      </AnimatePresence>
    </div>
  )
}

// ── CompareModal ──────────────────────────────────────────────────────────────

function CompareModal({ offers, onClose }: { offers: CreditOffer[]; onClose: () => void }) {
  const { i18n } = useTranslation()
  const lang = i18n.language
  const getLocalized = (field: Record<string, string> | string | undefined | null) => {
    if (!field) return ''
    if (typeof field === 'string') return field
    return field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || ''
  }

  const rows: { label: string; render: (o: CreditOffer) => React.ReactNode }[] = [
    { label: 'Score', render: o => <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${badgeStyle(o.score)}`}>{o.score}/100</span> },
    { label: 'Taux annuel', render: o => <span className="font-bold text-primary">{o.interest_rate}%</span> },
    { label: 'Montant', render: o => <span className="text-xs">{fmt(Number(o.min_amount))} – {fmt(Number(o.max_amount))} TND</span> },
    { label: 'Durée', render: o => <span className="text-xs">{o.min_duration_months} – {o.max_duration_months} mois</span> },
    { label: 'Besoin cible', render: o => <span className="text-xs capitalize">{o.target_need}</span> },
    { label: 'Secteurs', render: o => o.sectors.length > 0 ? <span className="text-xs">{o.sectors.map(s => getLocalized(s.name)).join(', ')}</span> : <span className="text-xs text-gray-400">Tous</span> },
  ]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={onClose} />
      <motion.div
        initial={{ scale: 0.93, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.93, opacity: 0 }}
        className="relative bg-white rounded-2xl shadow-2xl w-full max-w-3xl z-10 overflow-hidden"
      >
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          <div className="flex items-center gap-2">
            <GitCompare size={18} className="text-deep-blue" />
            <h2 className="font-bold text-deep-blue">Comparaison des offres</h2>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            <X size={20} />
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-slate-50 border-b border-gray-100">
                <th className="text-left px-5 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide w-32">Critère</th>
                {offers.map(o => (
                  <th key={o.id} className="px-5 py-3 text-center">
                    <p className="font-bold text-deep-blue text-sm leading-tight">{getLocalized(o.title)}</p>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {rows.map(row => (
                <tr key={row.label} className="hover:bg-slate-50 transition-colors">
                  <td className="px-5 py-3 text-xs font-semibold text-gray-500">{row.label}</td>
                  {offers.map(o => (
                    <td key={o.id} className="px-5 py-3 text-center">{row.render(o)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="px-6 py-4 border-t border-gray-100 flex justify-end">
          <button onClick={onClose} className="px-5 py-2 rounded-xl bg-deep-blue text-white text-sm font-semibold hover:bg-deep-blue/90 transition-colors">
            Fermer
          </button>
        </div>
      </motion.div>
    </div>
  )
}

// ── CompareBar ────────────────────────────────────────────────────────────────

function CompareBar({ count, onCompare, onClear }: { count: number; onCompare: () => void; onClear: () => void }) {
  return (
    <AnimatePresence>
      {count >= 2 && (
        <motion.div
          initial={{ y: 80, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 80, opacity: 0 }}
          className="fixed bottom-6 left-1/2 -translate-x-1/2 z-40 flex items-center gap-3 bg-deep-blue text-white px-5 py-3 rounded-2xl shadow-2xl"
        >
          <GitCompare size={16} />
          <span className="text-sm font-semibold">{count} offre{count > 1 ? 's' : ''} sélectionnée{count > 1 ? 's' : ''}</span>
          <button
            onClick={onCompare}
            className="bg-white text-deep-blue text-xs font-bold px-3 py-1.5 rounded-xl hover:bg-slate-100 transition-colors"
          >
            Comparer
          </button>
          <button onClick={onClear} className="text-white/70 hover:text-white transition-colors">
            <X size={16} />
          </button>
        </motion.div>
      )}
    </AnimatePresence>
  )
}

// ── Section ───────────────────────────────────────────────────────────────────

interface SectionProps {
  title: string
  icon?: React.ReactNode
  offers: CreditOffer[]
  collapsible?: boolean
  onApplied: () => void
  compareList: number[]
  onToggleCompare: (id: number) => void
}

function Section({ title, icon, offers, collapsible = false, onApplied, compareList, onToggleCompare }: SectionProps) {
  const [expanded, setExpanded] = useState(false)

  if (offers.length === 0 && !collapsible) return null
  if (offers.length === 0) return null

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {icon}
          <h2 className="text-base font-bold text-deep-blue">{title}</h2>
          <span className="text-xs text-gray-400 font-medium">({offers.length})</span>
        </div>
        {collapsible && (
          <button
            onClick={() => setExpanded(v => !v)}
            className="text-xs text-deep-blue font-semibold flex items-center gap-1 hover:underline"
          >
            {expanded ? 'Réduire' : 'Voir plus'}
            {expanded ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          </button>
        )}
      </div>

      <AnimatePresence initial={false}>
        {(!collapsible || expanded) && (
          <motion.div
            initial={collapsible ? { opacity: 0, height: 0 } : false}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden"
          >
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {offers.map(offer => (
                <OfferCard key={offer.id} offer={offer} onApplied={onApplied} compareList={compareList} onToggleCompare={onToggleCompare} />
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {collapsible && !expanded && (
        <div
          onClick={() => setExpanded(true)}
          className="glass rounded-2xl p-4 flex items-center justify-center gap-2 cursor-pointer hover:bg-slate-50 transition-colors border-2 border-dashed border-slate-200"
        >
          <ChevronDown size={16} className="text-gray-400" />
          <span className="text-sm text-gray-500">Voir {offers.length} offre{offers.length > 1 ? 's' : ''} supplémentaire{offers.length > 1 ? 's' : ''}</span>
        </div>
      )}
    </div>
  )
}

// ── Main Page ─────────────────────────────────────────────────────────────────

export default function CreditOffersPage() {
  const { push } = useToastStore()
  const [offers, setOffers] = useState<CreditOffer[]>([])
  const [mode, setMode] = useState<'rules' | 'ml'>('rules')
  const [loading, setLoading] = useState(true)
  const [filterNeed, setFilterNeed] = useState('')
  const [filterMaxAmount, setFilterMaxAmount] = useState(2000000)
  const [filterMaxDuration, setFilterMaxDuration] = useState(240)
  const appliedRef = useRef(0)
  const [compareList, setCompareList] = useState<number[]>([])
  const [compareOpen, setCompareOpen] = useState(false)

  function toggleCompare(id: number) {
    setCompareList(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : prev.length < 3 ? [...prev, id] : prev
    )
  }

  async function fetchOffers() {
    try {
      const res = await creditsApi.getRecommended()
      setOffers(res.data.offers)
      setMode(res.data.recommendation_mode)
    } catch {
      push('Impossible de charger les offres de crédit.', 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchOffers() }, [])

  function onApplied() {
    appliedRef.current += 1
    push('Votre demande a été soumise avec succès !', 'success')
  }

  // Apply filters — filter, then sort
  function getFilteredOffers(list: CreditOffer[]) {
    return list
      .filter(o =>
        (filterNeed === '' || o.target_need === filterNeed) &&
        Number(o.max_amount) <= filterMaxAmount &&
        o.max_duration_months <= filterMaxDuration
      )
      .sort((a, b) => b.score - a.score)
  }

  const top = getFilteredOffers(offers.filter(o => o.score >= 80))
  const mid = getFilteredOffers(offers.filter(o => o.score >= 50 && o.score < 80))
  const rest = getFilteredOffers(offers.filter(o => o.score < 50))

  const globalMaxAmount = offers.length ? Math.max(...offers.map(o => Number(o.max_amount))) : 2000000
  const globalMaxDuration = offers.length ? Math.max(...offers.map(o => o.max_duration_months)) : 240

  return (
    <SidebarLayout>
      <PageTransition>
        <div className="min-h-screen bg-surface p-4 md:p-8">
          <AnimatePresence>
            {compareOpen && compareList.length >= 2 && (
              <CompareModal
                offers={offers.filter(o => compareList.includes(o.id))}
                onClose={() => setCompareOpen(false)}
              />
            )}
          </AnimatePresence>
          <CompareBar
            count={compareList.length}
            onCompare={() => setCompareOpen(true)}
            onClear={() => setCompareList([])}
          />
          {/* Header */}
          <div className="mb-6">
            <div className="flex items-center gap-3 mb-1">
              <div className="w-10 h-10 rounded-xl bg-deep-blue flex items-center justify-center">
                <CreditCard size={20} className="text-white" />
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2 flex-wrap">
                  <h1 className="text-2xl font-black text-deep-blue">Offres de crédit</h1>
                  {mode === 'ml' && (
                    <span className="flex items-center gap-1 text-xs font-semibold px-2.5 py-1 rounded-full bg-deep-blue/10 text-deep-blue border border-deep-blue/20">
                      <Sparkles size={11} />
                      Propulsé par l'IA
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-500">
                  {mode === 'ml'
                    ? 'Classement personnalisé par notre moteur d\'apprentissage automatique'
                    : 'Toutes les offres classées selon votre profil'}
                </p>
              </div>
            </div>
          </div>

          {/* Filter bar */}
          <div className="glass rounded-2xl p-4 mb-6 flex flex-wrap gap-4 items-end">
            {/* Need filter */}
            <div className="flex-1 min-w-[160px]">
              <label className="form-label">Besoin</label>
              <select
                value={filterNeed}
                onChange={e => setFilterNeed(e.target.value)}
                className="form-input"
              >
                {NEEDS.map(n => (
                  <option key={n.value} value={n.value}>{n.label}</option>
                ))}
              </select>
            </div>

            {/* Max amount slider */}
            <div className="flex-1 min-w-[200px]">
              <div className="flex justify-between mb-1">
                <label className="form-label mb-0">Montant max</label>
                <span className="text-xs font-bold text-deep-blue">{fmt(filterMaxAmount)} TND</span>
              </div>
              <input
                type="range"
                min={0}
                max={globalMaxAmount}
                step={10000}
                value={filterMaxAmount}
                onChange={e => setFilterMaxAmount(Number(e.target.value))}
                className="w-full accent-deep-blue"
              />
            </div>

            {/* Max duration slider */}
            <div className="flex-1 min-w-[200px]">
              <div className="flex justify-between mb-1">
                <label className="form-label mb-0">Durée max</label>
                <span className="text-xs font-bold text-deep-blue">{filterMaxDuration} mois</span>
              </div>
              <input
                type="range"
                min={0}
                max={globalMaxDuration}
                step={6}
                value={filterMaxDuration}
                onChange={e => setFilterMaxDuration(Number(e.target.value))}
                className="w-full accent-deep-blue"
              />
            </div>

            <button
              onClick={() => {
                setFilterNeed('')
                setFilterMaxAmount(globalMaxAmount)
                setFilterMaxDuration(globalMaxDuration)
              }}
              className="text-xs text-gray-400 hover:text-gray-600 underline self-end pb-0.5"
            >
              Réinitialiser
            </button>
          </div>

          {/* Content */}
          {loading ? (
            <div className="flex items-center justify-center py-24">
              <div className="w-10 h-10 border-4 border-deep-blue border-t-transparent rounded-full animate-spin" />
            </div>
          ) : (
            <div className="space-y-8">
              <Section
                title="Sélectionnées pour vous"
                icon={<Star size={18} className="text-amber-500 fill-amber-400" />}
                offers={top}
                onApplied={onApplied}
                compareList={compareList}
                onToggleCompare={toggleCompare}
              />
              <Section
                title="Autres offres recommandées"
                offers={mid}
                onApplied={onApplied}
                compareList={compareList}
                onToggleCompare={toggleCompare}
              />
              <Section
                title="Toutes les offres disponibles"
                offers={rest}
                collapsible
                onApplied={onApplied}
                compareList={compareList}
                onToggleCompare={toggleCompare}
              />
              {offers.length === 0 && (
                <div className="glass rounded-2xl p-12 text-center">
                  <CreditCard size={40} className="text-gray-300 mx-auto mb-3" />
                  <p className="text-gray-500">Aucune offre disponible pour le moment.</p>
                </div>
              )}
            </div>
          )}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
