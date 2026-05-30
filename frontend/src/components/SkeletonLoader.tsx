type Variant = 'card' | 'table' | 'text' | 'profile'

interface Props {
  variant: Variant
  repeat?: number
}

function CardSkeleton() {
  return (
    <div className="bg-white rounded-2xl p-5 shadow border border-modern-gray animate-pulse">
      <div className="h-4 bg-gray-200 rounded w-1/3 mb-3" />
      <div className="h-8 bg-gray-200 rounded w-1/2 mb-4" />
      <div className="h-2 bg-gray-100 rounded w-full" />
    </div>
  )
}

function TableSkeleton() {
  return (
    <div className="bg-white rounded-2xl shadow border border-modern-gray overflow-hidden animate-pulse">
      <div className="h-10 bg-surface border-b border-modern-gray" />
      {Array.from({ length: 5 }).map((_, i) => (
        <div key={i} className="flex gap-4 px-4 py-3.5 border-b border-modern-gray last:border-0">
          <div className="h-4 bg-gray-200 rounded flex-1" />
          <div className="h-4 bg-gray-200 rounded flex-[2]" />
          <div className="h-4 bg-gray-100 rounded w-16" />
          <div className="h-4 bg-gray-100 rounded w-16" />
        </div>
      ))}
    </div>
  )
}

function TextSkeleton() {
  return (
    <div className="space-y-2 animate-pulse">
      <div className="h-4 bg-gray-200 rounded w-full" />
      <div className="h-4 bg-gray-200 rounded w-5/6" />
      <div className="h-4 bg-gray-100 rounded w-4/6" />
    </div>
  )
}

function ProfileSkeleton() {
  return (
    <div className="flex items-center gap-4 animate-pulse">
      <div className="w-12 h-12 rounded-full bg-gray-200 flex-shrink-0" />
      <div className="space-y-2 flex-1">
        <div className="h-4 bg-gray-200 rounded w-1/3" />
        <div className="h-3 bg-gray-100 rounded w-1/2" />
        <div className="h-3 bg-gray-100 rounded w-2/5" />
      </div>
    </div>
  )
}

const map: Record<Variant, () => JSX.Element> = {
  card: CardSkeleton,
  table: TableSkeleton,
  text: TextSkeleton,
  profile: ProfileSkeleton,
}

export default function SkeletonLoader({ variant, repeat = 1 }: Props) {
  const Component = map[variant]
  return (
    <>
      {Array.from({ length: repeat }).map((_, i) => (
        <Component key={i} />
      ))}
    </>
  )
}
