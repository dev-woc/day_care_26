import { cn } from '@/lib/utils'
import { Users, Baby, AlertTriangle, CheckCircle, XCircle, Phone } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import type { RoomStatus } from '@/lib/api'

const AGE_LABELS: Record<string, string> = {
  infant: 'Infant',
  toddler: 'Toddler',
  preschool: 'Preschool',
  pre_k: 'Pre-K',
}

const STATUS_CONFIG = {
  in_ratio: {
    label: 'IN RATIO',
    icon: CheckCircle,
    color: 'text-green-400',
    bg: 'bg-green-950',
    border: 'border-green-800',
    cardBorder: 'border-l-green-500',
  },
  warning: {
    label: 'WATCH',
    icon: AlertTriangle,
    color: 'text-amber-400',
    bg: 'bg-amber-950',
    border: 'border-amber-700',
    cardBorder: 'border-l-amber-500',
  },
  out_of_ratio: {
    label: 'OUT OF RATIO',
    icon: XCircle,
    color: 'text-red-400',
    bg: 'bg-red-950',
    border: 'border-red-800',
    cardBorder: 'border-l-red-500',
  },
}

interface Props {
  room: RoomStatus
  onCallout: (room: RoomStatus) => void
}

export function RoomCard({ room, onCallout }: Props) {
  const cfg = STATUS_CONFIG[room.status]
  const StatusIcon = cfg.icon
  const occupancyPct = room.licensed_capacity > 0
    ? Math.round((room.children_present / room.licensed_capacity) * 100)
    : 0
  const staffNeeded = room.children_present > 0
    ? Math.ceil(room.children_present / room.required_ratio_children)
    : 0

  return (
    <Card className={cn(
      'bg-slate-800 border-slate-700 border-l-4 transition-all',
      cfg.cardBorder
    )}>
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div>
            <CardTitle className="text-base font-semibold text-white">{room.name}</CardTitle>
            <span className="inline-block mt-1 px-2 py-0.5 rounded text-xs font-medium bg-slate-700 text-slate-300">
              {AGE_LABELS[room.age_group]}
            </span>
          </div>
          <span className={cn(
            'inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-semibold border',
            cfg.color, cfg.bg, cfg.border
          )}>
            <StatusIcon size={12} />
            {cfg.label}
          </span>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Counts row */}
        <div className="grid grid-cols-3 gap-3 text-center">
          <div>
            <p className="text-2xl font-bold text-white">{room.children_present}</p>
            <p className="text-xs text-slate-400 mt-0.5 flex items-center justify-center gap-1">
              <Baby size={11} /> Children
            </p>
          </div>
          <div>
            <p className="text-2xl font-bold text-white">{room.staff_present}</p>
            <p className="text-xs text-slate-400 mt-0.5 flex items-center justify-center gap-1">
              <Users size={11} /> Staff on floor
            </p>
          </div>
          <div>
            <p className={cn('text-2xl font-bold', staffNeeded > room.staff_present ? 'text-red-400' : 'text-slate-300')}>
              {staffNeeded}
            </p>
            <p className="text-xs text-slate-400 mt-0.5">Required</p>
          </div>
        </div>

        {/* Ratio display */}
        <p className="text-xs text-slate-400 text-center">
          Required ratio: <span className="text-slate-300 font-medium">1:{room.required_ratio_children}</span>
          {' · '}
          Current: <span className={cn('font-medium', cfg.color)}>
            1:{room.staff_present > 0
              ? Math.round(room.children_present / room.staff_present)
              : '∞'}
          </span>
        </p>

        {/* Capacity bar */}
        <div>
          <div className="flex justify-between text-xs text-slate-400 mb-1">
            <span>Capacity</span>
            <span>{room.children_present}/{room.licensed_capacity} ({occupancyPct}%)</span>
          </div>
          <Progress value={occupancyPct} className="h-1.5 bg-slate-700" />
        </div>

        {/* Staff on floor */}
        {room.staff_on_floor.length > 0 && (
          <div className="text-xs text-slate-400">
            <span className="text-slate-500">On floor: </span>
            {room.staff_on_floor.map(s => s.name).join(', ')}
          </div>
        )}

        {/* Callout button */}
        <Button
          variant="outline"
          size="sm"
          onClick={() => onCallout(room)}
          className="w-full border-slate-600 text-slate-300 hover:bg-slate-700 hover:text-white"
        >
          <Phone size={14} className="mr-2" />
          Report Call-Out
        </Button>
      </CardContent>
    </Card>
  )
}
