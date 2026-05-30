import { motion } from 'framer-motion'
import { Clock, CheckCircle2, XCircle, Circle, Power } from 'lucide-react'

type Status = 'pending' | 'accepted' | 'rejected' | 'active' | 'inactive'

const config: Record<Status, { bg: string; ring: string; icon: typeof Clock; label: string; dot: string }> = {
  pending:  {
    bg: 'bg-amber-50 text-amber-800',
    ring: 'ring-1 ring-amber-200',
    icon: Clock,
    label: 'En attente',
    dot: 'bg-amber-500',
  },
  accepted: {
    bg: 'bg-emerald-50 text-emerald-800',
    ring: 'ring-1 ring-emerald-200',
    icon: CheckCircle2,
    label: 'Acceptée',
    dot: 'bg-emerald-500',
  },
  rejected: {
    bg: 'bg-primary-50 text-primary-700',
    ring: 'ring-1 ring-primary-200',
    icon: XCircle,
    label: 'Refusée',
    dot: 'bg-primary',
  },
  active:   {
    bg: 'bg-emerald-50 text-emerald-800',
    ring: 'ring-1 ring-emerald-200',
    icon: Power,
    label: 'Actif',
    dot: 'bg-emerald-500',
  },
  inactive: {
    bg: 'bg-slate-100 text-slate-600',
    ring: 'ring-1 ring-slate-200',
    icon: Circle,
    label: 'Inactif',
    dot: 'bg-slate-400',
  },
}

export default function StatusBadge({ status, withIcon = false }: { status: Status; withIcon?: boolean }) {
  const { bg, ring, icon: Icon, label, dot } = config[status]
  const isPending = status === 'pending'

  return (
    <motion.span
      animate={isPending ? { opacity: [1, 0.7, 1] } : {}}
      transition={isPending ? { duration: 2, repeat: Infinity, ease: 'easeInOut' } : {}}
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-tight ${bg} ${ring}`}
    >
      {withIcon ? (
        <Icon size={11} strokeWidth={2.5} />
      ) : (
        <span className={`relative flex w-1.5 h-1.5`}>
          {isPending && (
            <span className={`absolute inline-flex h-full w-full rounded-full ${dot} opacity-60 animate-ping`} />
          )}
          <span className={`relative inline-flex rounded-full h-1.5 w-1.5 ${dot}`} />
        </span>
      )}
      {label}
    </motion.span>
  )
}
