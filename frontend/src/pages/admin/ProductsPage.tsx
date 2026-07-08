import { useEffect, useState } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, X, Edit2, PowerOff, Power, Trash2 } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { productsApi } from '../../api/products'

interface BankProduct {
  id: number
  nom: Record<string, string>
  type: 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'
  taux_interet: string | null
  conditions: Record<string, string>
  cible_profil: Record<string, string>
  description: Record<string, string>
  is_active: boolean
  created_at: string
}

const localizedSchema = z.object({
  fr: z.string().min(1, 'Requis'),
  en: z.string().optional().default(''),
  ar: z.string().optional().default(''),
})

const optionalLocalizedSchema = z.object({
  fr: z.string().optional().default(''),
  en: z.string().optional().default(''),
  ar: z.string().optional().default(''),
})

const productSchema = z.object({
  nom: localizedSchema,
  type: z.enum(['epargne', 'credit', 'assurance', 'investissement', 'retraite']),
  taux_interet: z.string().optional(),
  description: optionalLocalizedSchema,
  conditions: optionalLocalizedSchema,
  cible_profil: optionalLocalizedSchema,
})

type ProductForm = z.infer<typeof productSchema>

const LocalizedField = ({ label, name, register, error, isTextArea = false, single = false }: { label: string, name: keyof ProductForm, register: any, error?: any, isTextArea?: boolean, single?: boolean }) => (
  <div className="space-y-2">
    <label className="form-label">{label}</label>
    {single ? (
      isTextArea ? (
        <textarea {...register(`${name}.fr`)} className="form-input h-24" />
      ) : (
        <input {...register(`${name}.fr`)} className="form-input" />
      )
    ) : (
      <div className="grid grid-cols-3 gap-2">
        {isTextArea ? (
          <>
            <textarea {...register(`${name}.fr`)} className="form-input h-24" placeholder="FR" />
            <textarea {...register(`${name}.en`)} className="form-input h-24" placeholder="EN" />
            <textarea {...register(`${name}.ar`)} className="form-input h-24" placeholder="AR" />
          </>
        ) : (
          <>
            <input {...register(`${name}.fr`)} className="form-input" placeholder="FR" />
            <input {...register(`${name}.en`)} className="form-input" placeholder="EN" />
            <input {...register(`${name}.ar`)} className="form-input" placeholder="AR" />
          </>
        )}
      </div>
    )}
    {error?.fr && <p className="text-red-500 text-xs mt-1">{error.fr.message}</p>}
  </div>
)

const CONDITIONS_OPTIONS = [
  'Domiciliation bancaire obligatoire',
  'Revenu minimum mensuel > 1 000 DT',
  'Âge entre 18 et 65 ans',
  'Ancienneté client > 6 mois',
  'Absence de contentieux bancaire'
]

const CIBLE_OPTIONS = [
  'Étudiants',
  'Jeunes actifs',
  'Familles',
  'Entrepreneurs / Indépendants',
  'Retraités'
]

const CheckboxGroup = ({ options, value, onChange, label }: { options: string[], value: string, onChange: (val: string) => void, label: string }) => {
  const selected = value.split('\n').filter(Boolean)
  
  const toggleOption = (opt: string) => {
    const newSelected = selected.includes(opt) 
      ? selected.filter(s => s !== opt)
      : [...selected, opt]
    onChange(newSelected.join('\n'))
  }

  return (
    <div className="space-y-2">
      <label className="form-label">{label}</label>
      <div className="space-y-1 bg-surface p-3 rounded-lg border border-modern-gray">
        {options.map(opt => (
          <label key={opt} className="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
            <input 
              type="checkbox" 
              checked={selected.includes(opt)}
              onChange={() => toggleOption(opt)}
              className="accent-primary"
            />
            {opt}
          </label>
        ))}
      </div>
    </div>
  )
}

type FilterType = '' | 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'

function ProductCard({
  product,
  onEdit,
  onToggle,
  onDelete,
}: {
  product: BankProduct
  onEdit: (p: BankProduct) => void
  onToggle: (p: BankProduct) => void
  onDelete: (p: BankProduct) => void
}) {
  const { t, i18n } = useTranslation()
  const lang = i18n.language

  const getLocalized = (field: Record<string, string> | string) => {
    if (typeof field === 'string') return field
    if (!field) return ''
    const val = field[lang] || field['fr'] || ''
    return String(val)
  }

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-white rounded-2xl shadow border transition-all ${product.is_active ? 'border-modern-gray' : 'border-dashed border-gray-300 opacity-70'}`}
    >
      <div className="p-4 space-y-3">
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <div>
              <p className="font-semibold text-deep-blue text-sm leading-snug">{getLocalized(product.nom)}</p>
            </div>
          </div>
        </div>

        <p className="text-xs text-gray-500 line-clamp-2">{getLocalized(product.description)}</p>
      </div>

      <div className="border-t border-modern-gray px-4 py-2.5 flex items-center gap-2">
        <button
          onClick={() => onEdit(product)}
          className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold text-deep-blue hover:bg-surface py-1.5 rounded-lg transition-colors"
        >
          <Edit2 size={13} /> {t('products_page.btn_edit')}
        </button>
        <button
          onClick={() => onToggle(product)}
          className={`flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold py-1.5 rounded-lg transition-colors ${product.is_active ? 'text-primary hover:bg-red-50' : 'text-green-700 hover:bg-green-50'}`}
        >
          {product.is_active
            ? <><PowerOff size={13} /> {t('products_page.btn_deactivate')}</>
            : <><Power size={13} /> {t('products_page.btn_reactivate')}</>}
        </button>
      </div>
    </motion.div>
  )
}

function SkeletonCard() {
  return (
    <div className="bg-white rounded-2xl p-4 shadow animate-pulse space-y-3">
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-gray-200" />
        <div className="space-y-1 flex-1">
          <div className="h-4 bg-gray-200 rounded w-2/3" />
          <div className="h-3 bg-gray-100 rounded w-1/3" />
        </div>
      </div>
      <div className="h-3 bg-gray-100 rounded w-full" />
      <div className="h-3 bg-gray-100 rounded w-3/4" />
    </div>
  )
}


export default function ProductsPage() {
  const { t, i18n } = useTranslation()
  const { push } = useToastStore()

  const [products, setProducts] = useState<BankProduct[]>([])
  const [loading, setLoading] = useState(true)
  const [typeFilter, setTypeFilter] = useState<FilterType>('')
  const [showInactive, setShowInactive] = useState(true)

  const [modalOpen, setModalOpen] = useState(false)
  const [editingProduct, setEditingProduct] = useState<BankProduct | null>(null)
  const [saving, setSaving] = useState(false)

  const [toggleTarget, setToggleTarget] = useState<BankProduct | null>(null)

  const { register, handleSubmit, reset, control, formState: { errors } } = useForm<ProductForm>({
    resolver: zodResolver(productSchema),
  })

  async function fetchProducts() {
    setLoading(true)
    try {
      const res = await productsApi.list({ include_inactive: 'true', ordering: '-id' })
      const data: BankProduct[] = res.data.results ?? res.data
      console.log("Products fetched:", data);
      setProducts(data)
    } catch {
      push(t('products_page.toast_load_err'), 'error')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchProducts() }, [])

  function openCreate() {
    setEditingProduct(null)
    const empty = { fr: '', en: '', ar: '' }
    reset({ nom: empty, type: 'epargne', taux_interet: '', description: empty, conditions: empty, cible_profil: empty })
    setModalOpen(true)
  }

  const normalizeToLocale = (field: any) => {
    if (typeof field === 'string') return { fr: field, en: '', ar: '' }
    if (!field) return { fr: '', en: '', ar: '' }
    return {
      fr: field.fr || '',
      en: field.en || '',
      ar: field.ar || ''
    }
  }

  function openEdit(p: BankProduct) {
    setEditingProduct(p)
    reset({
      nom: normalizeToLocale(p.nom),
      type: p.type,
      taux_interet: p.taux_interet ?? '',
      description: normalizeToLocale(p.description),
      conditions: normalizeToLocale(p.conditions),
      cible_profil: normalizeToLocale(p.cible_profil),
    })
    setModalOpen(true)
  }

  async function onSubmit(data: ProductForm) {
    console.log("Submitting product data:", data);
    setSaving(true)
    try {
      const payload = {
        nom: { fr: data.nom.fr, en: data.nom.en || '', ar: data.nom.ar || '' },
        type: data.type,
        taux_interet: data.taux_interet || null,
        description: { fr: data.description?.fr || '', en: data.description?.en || '', ar: data.description?.ar || '' },
        conditions: { fr: data.conditions?.fr || '', en: data.conditions?.en || '', ar: data.conditions?.ar || '' },
        cible_profil: { fr: data.cible_profil?.fr || '', en: data.cible_profil?.en || '', ar: data.cible_profil?.ar || '' }
      }
      if (editingProduct) {
        await productsApi.update(editingProduct.id, payload)
        push(t('products_page.toast_updated'), 'success')
      } else {
        await productsApi.create(payload)
        push(t('products_page.toast_created'), 'success')
      }
      setModalOpen(false)
      fetchProducts()
    } catch {
      push(t('products_page.toast_save_err'), 'error')
    } finally {
      setSaving(false)
    }
  }

  async function handleToggle(p: BankProduct) {
    try {
      if (p.is_active) {
        await productsApi.update(p.id, { is_active: false })
        push(t('products_page.toast_deactivated'), 'info')
      } else {
        await productsApi.update(p.id, { is_active: true })
        push(t('products_page.toast_reactivated'), 'success')
      }
      fetchProducts()
    } catch {
      push(t('products_page.toast_toggle_err'), 'error')
    }
    setToggleTarget(null)
  }

  async function handleDelete(p: BankProduct) {
    if (!confirm(t('products_page.confirm_delete_msg', { name: typeof p.nom === 'string' ? p.nom : (p.nom[i18n.language] || p.nom['fr'] || 'N/A') }))) return
    try {
      await productsApi.delete(p.id)
      push(t('products_page.toast_deleted'), 'success')
      fetchProducts()
    } catch {
      push(t('products_page.toast_delete_err'), 'error')
    }
  }

  const filtered = products.filter((p) => {
    if (typeFilter && p.type !== typeFilter) return false
    if (!showInactive && !p.is_active) return false
    return true
  })

  return (
    <SidebarLayout>
      <PageTransition>

        <ConfirmDialog
          open={toggleTarget !== null}
          title={toggleTarget?.is_active ? t('products_page.confirm_deactivate_title') : t('products_page.confirm_reactivate_title')}
          message={
            toggleTarget
              ? toggleTarget.is_active
                ? t('products_page.confirm_deactivate_msg', { 
                    name: typeof toggleTarget.nom === 'string' 
                      ? toggleTarget.nom 
                      : (toggleTarget.nom[i18n.language] || toggleTarget.nom['fr'] || 'N/A')
                  })
                : t('products_page.confirm_reactivate_msg', { 
                    name: typeof toggleTarget.nom === 'string' 
                      ? toggleTarget.nom 
                      : (toggleTarget.nom[i18n.language] || toggleTarget.nom['fr'] || 'N/A')
                  })
              : ''
          }
          onConfirm={() => toggleTarget && handleToggle(toggleTarget)}
          onCancel={() => setToggleTarget(null)}
        />

        {/* Modal création / édition */}
        <AnimatePresence>
          {modalOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 backdrop-blur-sm p-4"
            >
              <motion.div
                initial={{ scale: 0.95, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.95, opacity: 0 }}
                className="bg-white rounded-2xl shadow-2xl w-full max-w-lg max-h-[90vh] overflow-y-auto"
              >
                <div className="flex items-center justify-between px-6 py-4 border-b border-modern-gray">
                  <h2 className="text-base font-bold text-deep-blue">
                    {editingProduct ? t('products_page.modal_edit_title') : t('products_page.modal_create_title')}
                  </h2>
                  <button onClick={() => setModalOpen(false)} className="text-gray-400 hover:text-gray-600">
                    <X size={20} />
                  </button>
                </div>

                <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
                  <div className="grid grid-cols-2 gap-4">
                    <div className="col-span-2">
                      <LocalizedField label={t('products_page.field_name')} name="nom" register={register} error={errors.nom} single={true} />
                    </div>
                    <div>
                      <label className="form-label">{t('products_page.field_type')}</label>
                      <select {...register('type')} className="form-input">
                        <option value="epargne">{t('product_types.epargne')}</option>
                        <option value="credit">{t('product_types.credit')}</option>
                        <option value="assurance">{t('product_types.assurance')}</option>
                        <option value="investissement">{t('product_types.investissement')}</option>
                        <option value="retraite">{t('product_types.retraite')}</option>
                      </select>
                    </div>
                    <div>
                      <label className="form-label">{t('products_page.field_rate')}</label>
                      <input type="number" step="0.01" min="0" {...register('taux_interet')} className="form-input" placeholder={t('products_page.field_rate_ph')} />
                      {errors.taux_interet && <p className="text-red-500 text-xs mt-1">{errors.taux_interet.message}</p>}
                    </div>
                  </div>

                  <LocalizedField label={t('products_page.field_desc')} name="description" register={register} error={errors.description} isTextArea={true} single={true} />
                  
                  <Controller
                    name="conditions"
                    control={control}
                    render={({ field }) => (
                      <CheckboxGroup 
                        label={t('products_page.field_conditions')} 
                        options={CONDITIONS_OPTIONS} 
                        value={field.value?.fr ?? ''} 
                        onChange={(val) => field.onChange({...field.value, fr: val})} 
                      />
                    )}
                  />
                  
                  <Controller
                    name="cible_profil"
                    control={control}
                    render={({ field }) => (
                      <CheckboxGroup 
                        label={t('products_page.field_target')} 
                        options={CIBLE_OPTIONS} 
                        value={field.value?.fr ?? ''} 
                        onChange={(val) => field.onChange({...field.value, fr: val})} 
                      />
                    )}
                  />

                  <div className="flex gap-3 pt-2 border-t border-modern-gray">
                    <button type="button" onClick={() => setModalOpen(false)} className="flex-1 btn-outline text-sm py-2">
                      {t('common.cancel')}
                    </button>
                    <button type="submit" disabled={saving} className="flex-1 btn-primary text-sm py-2 disabled:opacity-60">
                      {saving
                        ? t('products_page.btn_saving')
                        : editingProduct
                          ? t('products_page.btn_update')
                          : t('products_page.btn_create')}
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
              <h1 className="text-xl font-bold text-deep-blue">{t('products_page.title')}</h1>
              {!loading && (
                <p className="text-sm text-gray-500">
                  {filtered.length === 1
                    ? t('products_page.count_one', { count: filtered.length })
                    : t('products_page.count_other', { count: filtered.length })}
                </p>
              )}
            </div>
            <button onClick={openCreate} className="flex items-center gap-2 btn-primary px-4 py-2 text-sm">
              <Plus size={16} /> {t('products_page.btn_new')}
            </button>
          </div>

          {/* Filters */}
          <div className="flex flex-wrap gap-3 bg-white rounded-2xl border border-modern-gray shadow p-4 items-center">
            <select
              value={typeFilter}
              onChange={(e) => setTypeFilter(e.target.value as FilterType)}
              className="form-input text-sm w-48"
            >
              <option value="">{t('products_page.filter_all_types')}</option>
              <option value="epargne">{t('product_types.epargne')}</option>
              <option value="credit">{t('product_types.credit')}</option>
              <option value="assurance">{t('product_types.assurance')}</option>
              <option value="investissement">{t('product_types.investissement')}</option>
              <option value="retraite">{t('product_types.retraite')}</option>
            </select>
            <label className="flex items-center gap-2 text-sm text-gray-600 cursor-pointer select-none">
              <input
                type="checkbox"
                checked={showInactive}
                onChange={(e) => setShowInactive(e.target.checked)}
                className="accent-deep-blue w-4 h-4"
              />
              {t('products_page.show_inactive')}
            </label>
          </div>

          {/* Grid */}
          {loading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} />)}
            </div>
          ) : filtered.length === 0 ? (
            <div className="bg-white rounded-2xl p-10 text-center shadow border border-modern-gray">
              <div className="w-16 h-16 bg-surface rounded-2xl flex items-center justify-center mx-auto mb-4">
                <Plus size={32} className="text-gray-400" />
              </div>
              <p className="text-gray-500 text-sm mb-4">{t('products_page.no_products')}</p>
              <button onClick={openCreate} className="btn-primary px-6 py-2 text-sm">
                {t('products_page.btn_new')}
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {filtered.map((p) => (
                <ProductCard
                  key={p.id}
                  product={p}
                  onEdit={openEdit}
                  onToggle={(prod) => setToggleTarget(prod)}
                  onDelete={(prod) => handleDelete(prod)}
                />
              ))}
            </div>
          )}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
