import { type AlertItem, api } from '@/lib/api'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'

const severityConfig = {
  critical: { badge: 'bg-red-950 text-red-400 border-red-800', bar: 'bg-red-500', label: 'Critical' },
  warning:  { badge: 'bg-amber-950 text-amber-400 border-amber-800', bar: 'bg-amber-500', label: 'Warning' },
  info:     { badge: 'bg-blue-950 text-blue-400 border-blue-800', bar: 'bg-blue-500', label: 'Info' },
} as const

interface Props {
  alerts: AlertItem[]
  loading?: boolean
  onResolve?: (id: string) => void
}

export function TopAlerts({ alerts, loading = false, onResolve }: Props) {
  if (loading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3].map(i => (
          <Skeleton key={i} className="h-16 w-full bg-slate-800" />
        ))}
      </div>
    )
  }

  if (alerts.length === 0) {
    return (
      <div className="flex items-center gap-2 text-green-400 py-4">
        <span className="text-lg">✓</span>
        <span className="text-sm">No active alerts — center is fully operational</span>
      </div>
    )
  }

  async function handleAction(alert: AlertItem) {
    await api.resolveAlert(alert.id)
    onResolve?.(alert.id)
  }

  return (
    <div className="space-y-3">
      {alerts.map(alert => {
        const cfg = severityConfig[alert.severity]
        return (
          <div key={alert.id} className="flex items-center gap-3 p-3 rounded-lg bg-slate-800 border border-slate-700">
            <div className={cn("w-1 h-10 rounded-full flex-shrink-0", cfg.bar)} />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-0.5">
                <Badge className={cn("text-xs border", cfg.badge)}>{cfg.label}</Badge>
                <span className="text-xs text-slate-400 truncate">{alert.category}</span>
              </div>
              <p className="text-sm text-slate-200 truncate">{alert.title}</p>
            </div>
            {alert.action_label && (
              <button
                onClick={() => { void handleAction(alert) }}
                className="flex-shrink-0 px-3 py-1.5 text-xs font-medium rounded-md bg-slate-700 text-slate-200 hover:bg-slate-600 transition-colors whitespace-nowrap"
              >
                {alert.action_label}
              </button>
            )}
          </div>
        )
      })}
    </div>
  )
}
