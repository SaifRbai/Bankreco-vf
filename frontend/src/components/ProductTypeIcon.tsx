import { PiggyBank, CreditCard, Shield, TrendingUp, Clock } from 'lucide-react'

type ProductType = 'epargne' | 'credit' | 'assurance' | 'investissement' | 'retraite'

const config: Record<ProductType, { Icon: typeof PiggyBank; label: string; color: string }> = {
  epargne: { Icon: PiggyBank, label: 'Épargne', color: 'text-blue-600 bg-blue-50' },
  credit: { Icon: CreditCard, label: 'Crédit', color: 'text-primary bg-red-50' },
  assurance: { Icon: Shield, label: 'Assurance', color: 'text-deep-blue bg-blue-50' },
  investissement: { Icon: TrendingUp, label: 'Investissement', color: 'text-gold bg-yellow-50' },
  retraite: { Icon: Clock, label: 'Retraite', color: 'text-purple-600 bg-purple-50' },
}

interface Props {
  type: ProductType
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
}

export default function ProductTypeIcon({ type, size = 'md', showLabel = false }: Props) {
  const { Icon, label, color } = config[type] || config.epargne
  const sizes = { sm: 'w-6 h-6 p-1', md: 'w-10 h-10 p-2', lg: 'w-16 h-16 p-3' }
  const iconSizes = { sm: 16, md: 22, lg: 36 }
  return (
    <div className="flex items-center gap-2">
      <div className={`${sizes[size]} rounded-xl ${color} flex items-center justify-center`}>
        <Icon size={iconSizes[size]} />
      </div>
      {showLabel && <span className="text-sm font-medium text-gray-600">{label}</span>}
    </div>
  )
}
