import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, X, Edit2, Trash2, CreditCard, Tag } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { adminApi } from '../../api/admin'

interface Sector { id: number; name: Record<string, string> | string; description: Record<string, string> | string }
interface CreditOffer {
  id: number; title: Record<string, string> | string; description: Record<string, string> | string
  min_amount: number; max_amount: number
  min_duration_months: number; max_duration_months: number
  interest_rate: number; target_need: string
  min_company_age_years: number; sectors: Sector[]
  created_at: string
}

const NEED_CHOICES = ['investissement', 'trésorerie', 'équipement', 'immobilier', 'export'] as const

const offerSchema = z.object({
  title: z.string().min(2, 'Min 2 caractères'),
  description: z.string().min(10, 'Min 10 caractères'),
  min_amount: z.coerce.number().positive('Positif requis'),
  max_amount: z.coerce.number().positive('Positif requis'),
  min_duration_months: z.coerce.number().int().min(1),
  max_duration_months: z.coerce.number().int().min(1),
  interest_rate: z.coerce.number().min(0).max(100),
  target_need: z.enum(NEED_CHOICES),
  min_company_age_years: z.coerce.number().int().min(0),
  sector_ids: z.array(z.number()).default([]),
})
type OfferForm = z.infer<typeof offerSchema>

const sectorSchema = z.object({
  name: z.string().min(2, 'Min 2 caractères'),
  description: z.string().optional(),
})
type SectorForm = z.infer<typeof sectorSchema>

const NEED_LABELS: Record<string, string> = {
  investissement: 'Investissement', 'trésorerie': 'Trésorerie',
  'équipement': 'Équipement', immobilier: 'Immobilier', export: 'Export',
}

function OfferCard({ offer, onEdit, onDelete }: { offer: CreditOffer; onEdit: (o: CreditOffer) => void; onDelete: (o: CreditOffer) => void }) {
  const { i18n } = useTranslation()
  const lang = i18n.language
  
  const getLocalized = (field: Record<string, string> | string | undefined | null) => {
    if (!field) return ''
    if (typeof field === 'string') return field
    return field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || ''
  }

  return (
    <motion.div layout initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl shadow border border-modern-gray">
      <div className="p-4 space-y-3">
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-deep-blue/10 flex items-center justify-center">
              <CreditCard size={16} className="text-deep-blue" />
            </div>
            <div>
              <p className="font-semibold text-deep-blue text-sm leading-snug">{getLocalized(offer.title)}</p>
              <span className="inline-block text-[11px] font-medium px-2 py-0.5 rounded-full bg-primary/10 text-primary mt-0.5">
                {NEED_LABELS[offer.target_need] ?? offer.target_need}
              </span>
            </div>
          </div>
        </div>

        <p className="text-xs text-gray-500 line-clamp-2">{getLocalized(offer.description)}</p>

        <div className="grid grid-cols-2 gap-2 text-xs text-gray-600">
          <div><span className="font-medium text-gray-400">Montant :</span> {Number(offer.min_amount).toLocaleString()} – {Number(offer.max_amount).toLocaleString()} TND</div>
          <div><span className="font-medium text-gray-400">Durée :</span> {offer.min_duration_months} – {offer.max_duration_months} mois</div>
          <div><span className="font-medium text-gray-400">Taux :</span> {offer.interest_rate}%</div>
          <div><span className="font-medium text-gray-400">Ancienneté min :</span> {offer.min_company_age_years} an(s)</div>
        </div>

        {offer.sectors.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {offer.sectors.map((s) => (
              <span key={s.id} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-surface text-xs text-gray-500 border border-modern-gray">
                <Tag size={9} /> {getLocalized(s.name)}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="border-t border-modern-gray px-4 py-2.5 flex items-center gap-2">
        <button onClick={() => onEdit(offer)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold text-deep-blue hover:bg-surface py-1.5 rounded-lg transition-colors">
          <Edit2 size={13} /> Modifier
        </button>
        <button onClick={() => onDelete(offer)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold text-primary hover:bg-red-50 py-1.5 rounded-lg transition-colors">
          <Trash2 size={13} /> Supprimer
        </button>
      </div>
    </motion.div>
  )
}

export default function CreditOffersAdminPage() {
  const { t, i18n } = useTranslation()
  const { push } = useToastStore()
  const lang = i18n.language

  const getLocalized = (field: Record<string, string> | string | undefined | null) => {
    if (!field) return ''
    if (typeof field === 'string') return field
    return field[lang] || field['fr'] || field['en'] || Object.values(field)[0] || ''
  }

  const [offers, setOffers] = useState<CreditOffer[]>([])
  const [sectors, setSectors] = useState<Sector[]>([])
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState<'offers' | 'sectors'>('offers')

  // Offer modal
  const [offerModal, setOfferModal] = useState(false)
  const [editingOffer, setEditingOffer] = useState<CreditOffer | null>(null)
  const [savingOffer, setSavingOffer] = useState(false)
  const [deleteTarget, setDeleteTarget] = useState<CreditOffer | null>(null)

  // Sector modal
  const [sectorModal, setSectorModal] = useState(false)
  const [editingSector, setEditingSector] = useState<Sector | null>(null)
  const [savingSector, setSavingSector] = useState(false)
  const [deleteSectorTarget, setDeleteSectorTarget] = useState<Sector | null>(null)
  const [selectedSectorIds, setSelectedSectorIds] = useState<number[]>([])

  const offerForm = useForm<OfferForm>({ resolver: zodResolver(offerSchema) as any })
  const sectorForm = useForm<SectorForm>({ resolver: zodResolver(sectorSchema) as any })

  async function fetchAll() {
    setLoading(true)
    try {
      const [o, s] = await Promise.all([adminApi.listCreditOffers(), adminApi.listSectors()])
      setOffers(o.data)
      setSectors(s.data)
    } catch {
      push(t('credit_offers_admin.toast_load_err'), 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchAll() }, [])

  // --- Offer handlers ---
  function openCreateOffer() {
    setEditingOffer(null)
    setSelectedSectorIds([])
    offerForm.reset({ title: '', description: '', min_amount: 0, max_amount: 0, min_duration_months: 12, max_duration_months: 60, interest_rate: 5, target_need: 'investissement', min_company_age_years: 0, sector_ids: [] })
    setOfferModal(true)
  }

  function openEditOffer(offer: CreditOffer) {
    setEditingOffer(offer)
    const ids = offer.sectors.map((s) => s.id)
    setSelectedSectorIds(ids)
    
    // Already using component-level getLocalized

    offerForm.reset({
      title: getLocalized(offer.title),
      description: getLocalized(offer.description),
      min_amount: offer.min_amount,
      max_amount: offer.max_amount,
      min_duration_months: offer.min_duration_months,
      max_duration_months: offer.max_duration_months,
      interest_rate: offer.interest_rate,
      target_need: offer.target_need as OfferForm['target_need'],
      min_company_age_years: offer.min_company_age_years,
      sector_ids: ids,
    })
    setOfferModal(true)
  }

  function toggleSectorId(id: number) {
    setSelectedSectorIds((prev) => prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id])
  }

  async function onSubmitOffer(data: OfferForm) {
    setSavingOffer(true)
    try {
      // Re-wrap localized fields into the expected JSON structure
      const payload = { 
        ...data, 
        title: { fr: data.title, en: '', ar: '' },
        description: { fr: data.description, en: '', ar: '' },
        sector_ids: selectedSectorIds 
      }
      
      if (editingOffer) {
        await adminApi.updateCreditOffer(editingOffer.id, payload)
        push(t('credit_offers_admin.toast_updated'), 'success')
      } else {
        await adminApi.createCreditOffer(payload)
        push(t('credit_offers_admin.toast_created'), 'success')
      }
      setOfferModal(false)
      fetchAll()
    } catch {
      push(t('credit_offers_admin.toast_save_err'), 'error')
    } finally {
      setSavingOffer(false)
    }
  }

  async function handleDeleteOffer(offer: CreditOffer) {
    try {
      await adminApi.deleteCreditOffer(offer.id)
      push(t('credit_offers_admin.toast_deleted'), 'info')
      fetchAll()
    } catch {
      push(t('credit_offers_admin.toast_delete_err'), 'error')
    }
    setDeleteTarget(null)
  }

  // --- Sector handlers ---
  function openCreateSector() {
    setEditingSector(null)
    sectorForm.reset({ name: '', description: '' })
    setSectorModal(true)
  }

  function openEditSector(s: Sector) {
    setEditingSector(s)
    sectorForm.reset({ name: getLocalized(s.name), description: getLocalized(s.description) })
    setSectorModal(true)
  }

  async function onSubmitSector(data: SectorForm) {
    setSavingSector(true)
    try {
      if (editingSector) {
        await adminApi.updateSector(editingSector.id, data)
        push(t('credit_offers_admin.toast_sector_updated'), 'success')
      } else {
        await adminApi.createSector(data)
        push(t('credit_offers_admin.toast_sector_created'), 'success')
      }
      setSectorModal(false)
      fetchAll()
    } catch {
      push(t('credit_offers_admin.toast_sector_save_err'), 'error')
    } finally {
      setSavingSector(false)
    }
  }

  async function handleDeleteSector(s: Sector) {
    try {
      await adminApi.deleteSector(s.id)
      push(t('credit_offers_admin.toast_sector_deleted'), 'info')
      fetchAll()
    } catch {
      push(t('credit_offers_admin.toast_sector_delete_err'), 'error')
    }
    setDeleteSectorTarget(null)
  }

  return (
    <SidebarLayout>
      <PageTransition>
        <ConfirmDialog
          open={deleteTarget !== null}
          title={t('credit_offers_admin.confirm_delete_offer_title')}
          message={t('credit_offers_admin.confirm_delete_offer_msg', { name: deleteTarget?.title })}
          onConfirm={() => deleteTarget && handleDeleteOffer(deleteTarget)}
          onCancel={() => setDeleteTarget(null)}
        />
        <ConfirmDialog
          open={deleteSectorTarget !== null}
          title={t('credit_offers_admin.confirm_delete_sector_title')}
          message={t('credit_offers_admin.confirm_delete_sector_msg', { name: deleteSectorTarget?.name })}
          onConfirm={() => deleteSectorTarget && handleDeleteSector(deleteSectorTarget)}
          onCancel={() => setDeleteSectorTarget(null)}
        />

        {/* Offer Modal */}
        <AnimatePresence>
          {offerModal && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
              <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
                <div className="flex items-center justify-between px-6 py-4 border-b border-modern-gray">
                  <h2 className="text-base font-bold text-deep-blue">
                    {editingOffer ? t('credit_offers_admin.modal_edit_offer') : t('credit_offers_admin.modal_create_offer')}
                  </h2>
                  <button onClick={() => setOfferModal(false)} className="text-gray-400 hover:text-gray-600"><X size={20} /></button>
                </div>
                <form onSubmit={offerForm.handleSubmit(onSubmitOffer as any)} className="p-6 space-y-4">
                  <div>
                    <label className="form-label">{t('credit_offers_admin.field_title')} *</label>
                    <input {...offerForm.register('title')} className="form-input" placeholder="ex: Crédit Investissement PME" />
                    {offerForm.formState.errors.title && <p className="form-error">{offerForm.formState.errors.title.message}</p>}
                  </div>
                  <div>
                    <label className="form-label">{t('credit_offers_admin.field_desc')} *</label>
                    <textarea {...offerForm.register('description')} rows={3} className="form-input resize-none" />
                    {offerForm.formState.errors.description && <p className="form-error">{offerForm.formState.errors.description.message}</p>}
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_min_amount')} (TND) *</label>
                      <input type="number" min={0} step="1000" {...offerForm.register('min_amount')} className="form-input" />
                      {offerForm.formState.errors.min_amount && <p className="form-error">{offerForm.formState.errors.min_amount.message}</p>}
                    </div>
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_max_amount')} (TND) *</label>
                      <input type="number" min={0} step="1000" {...offerForm.register('max_amount')} className="form-input" />
                      {offerForm.formState.errors.max_amount && <p className="form-error">{offerForm.formState.errors.max_amount.message}</p>}
                    </div>
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_min_duration')} (mois) *</label>
                      <input type="number" min={1} {...offerForm.register('min_duration_months')} className="form-input" />
                    </div>
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_max_duration')} (mois) *</label>
                      <input type="number" min={1} {...offerForm.register('max_duration_months')} className="form-input" />
                    </div>
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_rate')} (%) *</label>
                      <input type="number" min={0} max={100} step="0.01" {...offerForm.register('interest_rate')} className="form-input" />
                    </div>
                    <div>
                      <label className="form-label">{t('credit_offers_admin.field_min_age')} *</label>
                      <input type="number" min={0} {...offerForm.register('min_company_age_years')} className="form-input" />
                    </div>
                  </div>
                  <div>
                    <label className="form-label">{t('credit_offers_admin.field_need')} *</label>
                    <select {...offerForm.register('target_need')} className="form-input">
                      {NEED_CHOICES.map((n) => (
                        <option key={n} value={n}>{NEED_LABELS[n]}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="form-label mb-2 block">{t('credit_offers_admin.field_sectors')}</label>
                    <div className="flex flex-wrap gap-2">
                      {sectors.map((s) => (
                        <button key={s.id} type="button" onClick={() => toggleSectorId(s.id)}
                          className={`px-3 py-1.5 rounded-full text-sm font-medium border transition-all ${selectedSectorIds.includes(s.id) ? 'bg-deep-blue text-white border-deep-blue' : 'bg-white text-gray-600 border-modern-gray hover:border-deep-blue'}`}>
                          {getLocalized(s.name)}
                        </button>
                      ))}
                      {sectors.length === 0 && <p className="text-xs text-gray-400">{t('credit_offers_admin.no_sectors_available')}</p>}
                    </div>
                  </div>
                  <div className="flex gap-3 pt-2 border-t border-modern-gray">
                    <button type="button" onClick={() => setOfferModal(false)} className="flex-1 btn-outline text-sm py-2">{t('common.cancel')}</button>
                    <button type="submit" disabled={savingOffer} className="flex-1 btn-primary text-sm py-2 disabled:opacity-60">
                      {savingOffer ? t('credit_offers_admin.btn_saving') : editingOffer ? t('common.update') : t('common.create')}
                    </button>
                  </div>
                </form>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Sector Modal */}
        <AnimatePresence>
          {sectorModal && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4">
              <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl w-full max-w-md">
                <div className="flex items-center justify-between px-6 py-4 border-b border-modern-gray">
                  <h2 className="text-base font-bold text-deep-blue">
                    {editingSector ? t('credit_offers_admin.modal_edit_sector') : t('credit_offers_admin.modal_create_sector')}
                  </h2>
                  <button onClick={() => setSectorModal(false)} className="text-gray-400 hover:text-gray-600"><X size={20} /></button>
                </div>
                <form onSubmit={sectorForm.handleSubmit(onSubmitSector as any)} className="p-6 space-y-4">
                  <div>
                    <label className="form-label">{t('credit_offers_admin.sector_name')} *</label>
                    <input {...sectorForm.register('name')} className="form-input" placeholder="ex: Agriculture" />
                    {sectorForm.formState.errors.name && <p className="form-error">{sectorForm.formState.errors.name.message}</p>}
                  </div>
                  <div>
                    <label className="form-label">{t('credit_offers_admin.sector_desc')}</label>
                    <textarea {...sectorForm.register('description')} rows={2} className="form-input resize-none" />
                  </div>
                  <div className="flex gap-3 pt-2 border-t border-modern-gray">
                    <button type="button" onClick={() => setSectorModal(false)} className="flex-1 btn-outline text-sm py-2">{t('common.cancel')}</button>
                    <button type="submit" disabled={savingSector} className="flex-1 btn-primary text-sm py-2 disabled:opacity-60">
                      {savingSector ? t('credit_offers_admin.btn_saving') : editingSector ? t('common.update') : t('common.create')}
                    </button>
                  </div>
                </form>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="space-y-4 pb-10">
          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div>
              <h1 className="text-xl font-bold text-deep-blue">{t('credit_offers_admin.title')}</h1>
              {!loading && (
                <p className="text-sm text-gray-500">
                  {tab === 'offers'
                    ? t('credit_offers_admin.count_offers', { count: offers.length })
                    : t('credit_offers_admin.count_sectors', { count: sectors.length })}
                </p>
              )}
            </div>
            <button
              onClick={tab === 'offers' ? openCreateOffer : openCreateSector}
              className="flex items-center gap-2 btn-primary px-4 py-2 text-sm"
            >
              <Plus size={16} />
              {tab === 'offers' ? t('credit_offers_admin.btn_new_offer') : t('credit_offers_admin.btn_new_sector')}
            </button>
          </div>

          {/* Tabs */}
          <div className="flex gap-1 p-1 bg-surface rounded-xl w-fit border border-modern-gray">
            {(['offers', 'sectors'] as const).map((t2) => (
              <button key={t2} onClick={() => setTab(t2)}
                className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${tab === t2 ? 'bg-white text-deep-blue shadow-sm' : 'text-gray-500 hover:text-gray-700'}`}>
                {t2 === 'offers' ? t('credit_offers_admin.tab_offers') : t('credit_offers_admin.tab_sectors')}
              </button>
            ))}
          </div>

          {/* Offers grid */}
          {tab === 'offers' && (
            loading ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="bg-white rounded-2xl p-4 shadow animate-pulse space-y-3">
                    <div className="flex items-center gap-2.5"><div className="w-9 h-9 rounded-xl bg-gray-200" /><div className="h-4 bg-gray-200 rounded w-2/3" /></div>
                    <div className="h-3 bg-gray-100 rounded w-full" />
                    <div className="h-3 bg-gray-100 rounded w-3/4" />
                  </div>
                ))}
              </div>
            ) : offers.length === 0 ? (
              <div className="bg-white rounded-2xl p-10 text-center shadow border border-modern-gray">
                <p className="text-gray-400 text-sm">{t('credit_offers_admin.no_offers')}</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {offers.map((o) => (
                  <OfferCard key={o.id} offer={o} onEdit={openEditOffer} onDelete={(off) => setDeleteTarget(off)} />
                ))}
              </div>
            )
          )}

          {/* Sectors list */}
          {tab === 'sectors' && (
            loading ? (
              <div className="space-y-2">
                {Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="bg-white rounded-xl p-4 shadow animate-pulse h-14" />
                ))}
              </div>
            ) : sectors.length === 0 ? (
              <div className="bg-white rounded-2xl p-10 text-center shadow border border-modern-gray">
                <p className="text-gray-400 text-sm">{t('credit_offers_admin.no_sectors')}</p>
              </div>
            ) : (
              <div className="bg-white rounded-2xl shadow border border-modern-gray overflow-hidden">
                <table className="w-full text-sm">
                  <thead className="bg-surface border-b border-modern-gray">
                    <tr>
                      <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">{t('credit_offers_admin.col_sector_name')}</th>
                      <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">{t('credit_offers_admin.col_sector_desc')}</th>
                      <th className="text-right px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">{t('credit_offers_admin.col_actions')}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-modern-gray">
                    {sectors.map((s) => (
                      <tr key={s.id} className="hover:bg-surface/50 transition-colors">
                        <td className="px-4 py-3 font-medium text-deep-blue">{getLocalized(s.name)}</td>
                        <td className="px-4 py-3 text-gray-500 text-xs">{getLocalized(s.description) || '—'}</td>
                        <td className="px-4 py-3 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <button onClick={() => openEditSector(s)} className="p-1.5 rounded-lg text-deep-blue hover:bg-surface transition-colors"><Edit2 size={14} /></button>
                            <button onClick={() => setDeleteSectorTarget(s)} className="p-1.5 rounded-lg text-primary hover:bg-red-50 transition-colors"><Trash2 size={14} /></button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )
          )}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
