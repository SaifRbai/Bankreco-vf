import { useEffect, useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { motion, AnimatePresence } from 'framer-motion'
import { Plus, X, Edit2, PowerOff, Power } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import SidebarLayout from '../../components/SidebarLayout'
import PageTransition from '../../components/PageTransition'
import ProductTypeIcon from '../../components/ProductTypeIcon'
import ConfirmDialog from '../../components/ConfirmDialog'
import { useToastStore } from '../../components/Toast'
import { productsApi } from '../../api/products'
import { translateProductType } from '../../utils/format'

interface BankProduct {
  id: number
  nom: string
  type: 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'
  taux_interet: string | null
  conditions: string
  cible_profil: string
  description: string
  is_active: boolean
  created_at: string
}

const productSchema = z.object({
  nom: z.string().min(2, 'Min 2 caractères'),
  type: z.enum(['epargne', 'credit', 'assurance', 'investissement', 'retraite']),
  taux_interet: z.string().optional(),
  description: z.string().min(10, 'Min 10 caractères'),
  conditions: z.string().min(5, 'Min 5 caractères'),
  cible_profil: z.string().min(3, 'Min 3 caractères'),
})

type ProductForm = z.infer<typeof productSchema>

type FilterType = '' | 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'

function ProductCard({
  product,
  onEdit,
  onToggle,
}: {
  product: BankProduct
  onEdit: (p: BankProduct) => void
  onToggle: (p: BankProduct) => void
}) {
  const { t } = useTranslation()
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
            <ProductTypeIcon type={product.type} size="sm" />
            <div>
              <p className="font-semibold text-deep-blue text-sm leading-snug">{product.nom}</p>
              <p className="text-xs text-gray-400">{translateProductType(product.type)}</p>
            </div>
          </div>
          <span className={`px-2 py-0.5 rounded-full text-xs font-medium flex-shrink-0 ${product.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'}`}>
            {product.is_active ? t('products_page.status_active') : t('products_page.status_inactive')}
          </span>
        </div>

        <p className="text-xs text-gray-500 line-clamp-2">{product.description}</p>

        {product.taux_interet && (
          <p className="text-sm font-bold text-gold">
            {product.taux_interet}% <span className="text-xs font-normal text-gray-400">{t('products_page.interest_rate_label')}</span>
          </p>
        )}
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
  const { t } = useTranslation()
  const { push } = useToastStore()

  const [products, setProducts] = useState<BankProduct[]>([])
  const [loading, setLoading] = useState(true)
  const [typeFilter, setTypeFilter] = useState<FilterType>('')
  const [showInactive, setShowInactive] = useState(true)

  const [modalOpen, setModalOpen] = useState(false)
  const [editingProduct, setEditingProduct] = useState<BankProduct | null>(null)
  const [saving, setSaving] = useState(false)

  const [toggleTarget, setToggleTarget] = useState<BankProduct | null>(null)

  const { register, handleSubmit, reset, formState: { errors } } = useForm<ProductForm>({
    resolver: zodResolver(productSchema),
  })

  async function fetchProducts() {
    setLoading(true)
    try {
      const res = await productsApi.list({ include_inactive: 'true' })
      const data: BankProduct[] = res.data.results ?? res.data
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
    reset({ nom: '', type: 'epargne', taux_interet: '', description: '', conditions: '', cible_profil: '' })
    setModalOpen(true)
  }

  function openEdit(p: BankProduct) {
    setEditingProduct(p)
    reset({
      nom: p.nom,
      type: p.type,
      taux_interet: p.taux_interet ?? '',
      description: p.description,
      conditions: p.conditions,
      cible_profil: p.cible_profil,
    })
    setModalOpen(true)
  }

  async function onSubmit(data: ProductForm) {
    setSaving(true)
    try {
      const payload = { ...data, taux_interet: data.taux_interet || null }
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
        await productsApi.delete(p.id)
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
            toggleTarget?.is_active
              ? t('products_page.confirm_deactivate_msg', { name: toggleTarget?.nom })
              : t('products_page.confirm_reactivate_msg', { name: toggleTarget?.nom })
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
                      <label className="form-label">{t('products_page.field_name')}</label>
                      <input {...register('nom')} className="form-input" placeholder={t('products_page.field_name_ph')} />
                      {errors.nom && <p className="form-error">{errors.nom.message}</p>}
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
                    </div>
                  </div>

                  <div>
                    <label className="form-label">{t('products_page.field_desc')}</label>
                    <textarea {...register('description')} rows={3} className="form-input resize-none" placeholder="Description complète du produit..." />
                    {errors.description && <p className="form-error">{errors.description.message}</p>}
                  </div>

                  <div>
                    <label className="form-label">{t('products_page.field_conditions')}</label>
                    <textarea {...register('conditions')} rows={2} className="form-input resize-none" placeholder={t('products_page.field_conditions_ph')} />
                    {errors.conditions && <p className="form-error">{errors.conditions.message}</p>}
                  </div>

                  <div>
                    <label className="form-label">{t('products_page.field_target')}</label>
                    <input {...register('cible_profil')} className="form-input" placeholder={t('products_page.field_target_ph')} />
                    {errors.cible_profil && <p className="form-error">{errors.cible_profil.message}</p>}
                  </div>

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
              <p className="text-gray-400 text-sm">{t('products_page.no_products')}</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {filtered.map((p) => (
                <ProductCard
                  key={p.id}
                  product={p}
                  onEdit={openEdit}
                  onToggle={(prod) => setToggleTarget(prod)}
                />
              ))}
            </div>
          )}
        </div>
      </PageTransition>
    </SidebarLayout>
  )
}
