import { motion } from 'framer-motion'

interface Props {
  icon: React.ReactNode
  title: string
  description: string
  action?: { label: string; onClick: () => void }
}

export default function EmptyState({ icon, title, description, action }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="flex flex-col items-center justify-center py-16 px-6 text-center bg-surface rounded-2xl border border-dashed border-modern-gray"
    >
      <div className="w-16 h-16 rounded-2xl bg-white shadow flex items-center justify-center text-gray-400 mb-4">
        {icon}
      </div>
      <h3 className="text-base font-bold text-deep-blue mb-1">{title}</h3>
      <p className="text-sm text-gray-500 max-w-xs">{description}</p>
      {action && (
        <button
          onClick={action.onClick}
          className="mt-5 btn-primary px-5 py-2 text-sm"
        >
          {action.label}
        </button>
      )}
    </motion.div>
  )
}
