import { motion } from 'framer-motion'
import { Clock, CheckCircle2, XCircle, Circle, Power } from 'lucide-react'
import { useTranslation } from 'react-i18next'

type Status = 'pending' | 'accepted' | 'rejected' | 'active' | 'inactive'

const config: Record<Status, { bg: string; ring: string; icon: typeof Clock; dot: string }> = {
  pending:  { bg: 'bg-amber-50 text-amber-800',    ring: 'ring-1 ring-amber-200',   icon: Clock,        dot: 'bg-amber-500'  },
  accepted: { bg: 'bg-emerald-50 text-emerald-800', ring: 'ring-1 ring-emerald-200', icon: CheckCircle2, dot: 'bg-emerald-500' },
  rejected: { bg: 'bg-primary-50 text-primary-700', ring: 'ring-1 ring-primary-200', icon: XCircle,      dot: 'bg-primary'    },
  active:   { bg: 'bg-emerald-50 text-emerald-800', ring: 'ring-1 ring-emerald-200', icon: Power,        dot: 'bg-emerald-500' },
  inactive: { bg: 'bg-slate-100 text-slate-600',    ring: 'ring-1 ring-slate-200',   icon: Circle,       dot: 'bg-slate-400'  },
}

export default function StatusBadge({ status, withIcon = false }: { status: Status; withIcon?: boolean }) {
  const { t } = useTranslation()
  const { bg, ring, icon: Icon, dot } = config[status]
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
        <span className="relative flex w-1.5 h-1.5">
          {isPending && (
            <span className={`absolute inline-flex h-full w-full rounded-full ${dot} opacity-60 animate-ping`} />
          )}
          <span className={`relative inline-flex rounded-full h-1.5 w-1.5 ${dot}`} />
        </span>
      )}
      {t(`status.${status}`)}
    </motion.span>
  )
}
