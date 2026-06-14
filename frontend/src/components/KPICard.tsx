import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'
import { TrendingUp, TrendingDown } from 'lucide-react'
import AnimatedCounter from './AnimatedCounter'

interface Props {
  title: string
  value: number
  icon: LucideIcon
  iconColor?: string
  suffix?: string
  alert?: boolean
  trend?: number
  accent?: 'red' | 'blue' | 'gold' | 'green'
}

const accents: Record<NonNullable<Props['accent']>, { bar: string; bg: string; iconBg: string; glow: string }> = {
  red:   {
    bar: 'bg-gradient-to-b from-primary to-primary-dark',
    bg: 'from-primary/5 to-transparent',
    iconBg: 'bg-gradient-to-br from-primary to-primary-dark text-white',
    glow: 'shadow-[0_8px_24px_-8px_rgba(200,16,46,0.5)]',
  },
  blue:  {
    bar: 'bg-gradient-to-b from-deep-blue to-deep-blue-dark',
    bg: 'from-deep-blue/5 to-transparent',
    iconBg: 'bg-gradient-to-br from-deep-blue to-deep-blue-dark text-white',
    glow: 'shadow-[0_8px_24px_-8px_rgba(30,58,95,0.5)]',
  },
  gold:  {
    bar: 'bg-gradient-to-b from-gold to-gold-dark',
    bg: 'from-gold/5 to-transparent',
    iconBg: 'bg-gradient-to-br from-gold to-gold-dark text-white',
    glow: 'shadow-[0_8px_24px_-8px_rgba(201,162,75,0.5)]',
  },
  green: {
    bar: 'bg-gradient-to-b from-emerald-400 to-emerald-600',
    bg: 'from-emerald-500/5 to-transparent',
    iconBg: 'bg-gradient-to-br from-emerald-400 to-emerald-600 text-white',
    glow: 'shadow-[0_8px_24px_-8px_rgba(16,185,129,0.5)]',
  },
}

export default function KPICard({
  title, value, icon: Icon, suffix = '', alert = false, trend, accent,
}: Props) {
  const tone = accents[accent ?? (alert ? 'red' : 'blue')]
  const TrendIcon = (trend ?? 0) >= 0 ? TrendingUp : TrendingDown

  return (
    <motion.div
      whileHover={{ y: -4 }}
      transition={{ type: 'spring', stiffness: 280, damping: 22 }}
      className="group relative bg-white rounded-2xl border border-slate-100 shadow-soft-lift overflow-hidden hover:shadow-card-hover transition-shadow duration-300"
    >
      {/* Left accent bar */}
      <span className={`absolute left-0 top-4 bottom-4 w-1 rounded-r ${tone.bar}`} />

      {/* Background gradient on hover */}
      <div className={`absolute inset-0 bg-gradient-to-br ${tone.bg} opacity-0 group-hover:opacity-100 transition-opacity duration-500`} />

      {/* Decorative corner glow */}
      <div className="absolute -top-10 -right-10 w-28 h-28 rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-700"
           style={{ background: 'radial-gradient(circle, rgba(200,16,46,0.18) 0%, transparent 70%)' }} />

      <div className="relative p-4">
        <div className="flex flex-col gap-3">
          <div className={`self-start w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 ${tone.iconBg} ${tone.glow} group-hover:scale-110 group-hover:rotate-3 transition-transform duration-300`}>
            <Icon size={17} strokeWidth={2.2} />
          </div>
          <div className="min-w-0">
            <p className="text-[11px] font-semibold uppercase tracking-[0.12em] text-slate-500 leading-tight">
              {title}
            </p>
            <p className={`text-2xl font-display font-extrabold mt-1 tracking-tight leading-none ${alert ? 'text-primary' : 'text-elegant-black'}`}>
              <AnimatedCounter value={value} suffix={suffix} />
            </p>
            {trend !== undefined && (
              <span className={`inline-flex items-center gap-1 mt-2 px-2 py-0.5 rounded-md text-[11px] font-bold ${
                trend >= 0 ? 'bg-emerald-50 text-emerald-700' : 'bg-primary-50 text-primary-700'
              }`}>
                <TrendIcon size={11} strokeWidth={2.5} />
                {Math.abs(trend)}% ce mois
              </span>
            )}
          </div>
        </div>
      </div>
    </motion.div>
  )
}
