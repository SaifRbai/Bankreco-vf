import { useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { CheckCircle, XCircle, AlertTriangle, Info, X } from 'lucide-react'

type ToastType = 'success' | 'error' | 'warning' | 'info'

interface Props {
  message: string
  type: ToastType
  onClose: () => void
  duration?: number
}

const config: Record<ToastType, { icon: typeof CheckCircle; border: string; bg: string }> = {
  success: { icon: CheckCircle, border: 'border-l-green-500', bg: 'bg-green-50' },
  error: { icon: XCircle, border: 'border-l-primary', bg: 'bg-red-50' },
  warning: { icon: AlertTriangle, border: 'border-l-amber-500', bg: 'bg-amber-50' },
  info: { icon: Info, border: 'border-l-blue-500', bg: 'bg-blue-50' },
}

export default function Toast({ message, type, onClose, duration = 4000 }: Props) {
  const { icon: Icon, border, bg } = config[type]

  useEffect(() => {
    const t = setTimeout(onClose, duration)
    return () => clearTimeout(t)
  }, [onClose, duration])

  return (
    <motion.div
      initial={{ opacity: 0, x: 50 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, x: 50 }}
      className={`flex items-center gap-3 p-4 rounded-xl shadow-lg border-l-4 ${border} ${bg} min-w-[300px] max-w-[420px]`}
    >
      <Icon size={20} className={type === 'error' ? 'text-primary' : ''} />
      <span className="flex-1 text-sm font-medium text-gray-800">{message}</span>
      <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
        <X size={16} />
      </button>
    </motion.div>
  )
}

// Toast container
import { create } from 'zustand'
interface ToastItem { id: string; message: string; type: ToastType }
interface ToastStore {
  toasts: ToastItem[]
  push: (message: string, type: ToastType) => void
  remove: (id: string) => void
}

export const useToastStore = create<ToastStore>((set) => ({
  toasts: [],
  push: (message, type) => {
    const id = Math.random().toString(36).slice(2)
    set((s) => ({ toasts: [...s.toasts, { id, message, type }] }))
  },
  remove: (id) => set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
}))

export function ToastContainer() {
  const { toasts, remove } = useToastStore()
  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2">
      <AnimatePresence>
        {toasts.map((t) => (
          <Toast key={t.id} message={t.message} type={t.type} onClose={() => remove(t.id)} />
        ))}
      </AnimatePresence>
    </div>
  )
}
