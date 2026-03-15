import { type LucideIcon } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

interface Props {
  label: string
  value: string | number
  sub?: string
  icon: LucideIcon
  iconColor?: string
  loading?: boolean
  status?: 'ok' | 'warn' | 'critical'
}

export function StatCard({ label, value, sub, icon: Icon, iconColor = 'text-indigo-400', loading = false, status }: Props) {
  const statusColors: Record<string, string> = {
    ok: 'border-l-4 border-l-green-500',
    warn: 'border-l-4 border-l-amber-500',
    critical: 'border-l-4 border-l-red-500',
  }

  return (
    <Card className={cn(
      "bg-slate-800 border-slate-700 hover:border-slate-600 transition-colors",
      status ? statusColors[status] : ''
    )}>
      <CardContent className="pt-5 pb-5">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <p className="text-xs text-slate-400 uppercase tracking-wide font-medium">{label}</p>
            {loading ? (
              <Skeleton className="h-8 w-20 mt-1 bg-slate-700" />
            ) : (
              <p className="text-2xl font-bold text-white mt-1">{value}</p>
            )}
            {sub && !loading && (
              <p className="text-xs text-slate-400 mt-1">{sub}</p>
            )}
          </div>
          <div className={cn("p-2 rounded-lg bg-slate-900", iconColor)}>
            <Icon size={20} />
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
