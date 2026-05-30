import { motion } from 'framer-motion'

interface Props {
  score: number
  showLabel?: boolean
  animated?: boolean
  size?: 'sm' | 'md' | 'lg'
}

function getGradient(score: number) {
  if (score >= 0.75) return 'from-emerald-400 via-emerald-500 to-emerald-600'
  if (score >= 0.5)  return 'from-amber-400 via-amber-500 to-orange-500'
  return 'from-primary via-primary-dark to-[#6B0010]'
}

function getGlow(score: number) {
  if (score >= 0.75) return 'shadow-[0_0_12px_rgba(16,185,129,0.45)]'
  if (score >= 0.5)  return 'shadow-[0_0_12px_rgba(245,158,11,0.45)]'
  return 'shadow-[0_0_12px_rgba(200,16,46,0.45)]'
}

const heights = { sm: 'h-1.5', md: 'h-2.5', lg: 'h-3' } as const

export default function ScoreBar({ score, showLabel = false, animated = true, size = 'md' }: Props) {
  const pct = Math.round(Math.max(0, Math.min(1, score)) * 100)
  const gradient = getGradient(score)
  const glow = getGlow(score)

  return (
    <div className="flex items-center gap-2.5">
      <div className={`relative flex-1 ${heights[size]} bg-slate-100 rounded-full overflow-hidden`}>
        <motion.div
          className={`relative h-full rounded-full bg-gradient-to-r ${gradient} ${glow}`}
          initial={animated ? { width: 0 } : { width: `${pct}%` }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 1.1, ease: [0.22, 1, 0.36, 1] }}
        >
          {/* Shimmer overlay */}
          <span className="absolute inset-0 bg-shine bg-[length:200%_100%] animate-shimmer opacity-60" />
        </motion.div>
      </div>
      {showLabel && (
        <span className={`text-sm font-bold min-w-[42px] text-right tabular-nums ${
          score >= 0.75 ? 'text-emerald-600' : score >= 0.5 ? 'text-amber-600' : 'text-primary'
        }`}>
          {pct}%
        </span>
      )}
    </div>
  )
}
