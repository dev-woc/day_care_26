import { cn } from '@/lib/utils'
import type { CertificationItem } from '@/lib/api'

export const CERT_LABELS: Record<string, string> = {
  cpr_first_aid: 'CPR/First Aid',
  background_check: 'BG Check',
  state_license: 'State Lic.',
  continuing_ed: 'Cont. Ed.',
  food_handler: 'Food Handler',
}

interface Props {
  cert: CertificationItem | undefined
}

export function CertBadge({ cert }: Props) {
  if (!cert) {
    return (
      <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-slate-700 text-slate-400">
        —
      </span>
    )
  }

  const { status, days_until_expiry } = cert

  if (status === 'expired') {
    return (
      <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-red-950 text-red-400 border border-red-800">
        EXPIRED
      </span>
    )
  }

  if (status === 'expiring_soon') {
    const urgent = days_until_expiry <= 30
    return (
      <span className={cn(
        "inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium border",
        urgent
          ? "bg-amber-950 text-amber-300 border-amber-700"
          : "bg-yellow-950 text-yellow-400 border-yellow-800"
      )}>
        {urgent && <span>⚠</span>}
        {days_until_expiry}d
      </span>
    )
  }

  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium bg-green-950 text-green-400 border border-green-800">
      <span className="w-1.5 h-1.5 rounded-full bg-green-400 inline-block" />
      OK
    </span>
  )
}
