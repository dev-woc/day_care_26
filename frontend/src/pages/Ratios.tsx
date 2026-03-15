import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { RefreshCw, CheckCircle, AlertTriangle, XCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { RoomCard } from '@/components/ratio/RoomCard'
import { CalloutModal } from '@/components/ratio/CalloutModal'
import { api, type RoomStatus } from '@/lib/api'

export default function Ratios() {
  const [rooms, setRooms] = useState<RoomStatus[]>([])
  const [loading, setLoading] = useState(true)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [calloutRoom, setCalloutRoom] = useState<RoomStatus | null>(null)
  const [modalOpen, setModalOpen] = useState(false)

  const fetchRatios = useCallback(async () => {
    try {
      const data = await api.getRatioStatus()
      setRooms(data)
      setLastUpdated(new Date())
    } catch {
      // silent — stale data remains
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void fetchRatios()
    const interval = setInterval(() => void fetchRatios(), 30_000)
    return () => clearInterval(interval)
  }, [fetchRatios])

  function handleCallout(room: RoomStatus) {
    setCalloutRoom(room)
    setModalOpen(true)
  }

  function handleModalClose() {
    setModalOpen(false)
    void fetchRatios()
  }

  // Summary counts
  const inRatioCount = rooms.filter(r => r.status === 'in_ratio').length
  const warningCount = rooms.filter(r => r.status === 'warning').length
  const outCount = rooms.filter(r => r.status === 'out_of_ratio').length

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-2xl font-semibold text-white">Staff Ratios</h1>
          <p className="text-slate-400 mt-1">
            Live ratio monitor
            {lastUpdated && (
              <span className="text-slate-500 ml-2 text-xs">
                · Updated {lastUpdated.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </span>
            )}
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => void fetchRatios()}
          disabled={loading}
          className="border-slate-600 text-slate-300 hover:bg-slate-700 hover:text-white"
        >
          <RefreshCw size={14} className={`mr-2 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </Button>
      </motion.div>

      {/* Summary bar */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.05 }}
        className="flex items-center gap-6 bg-slate-800 border border-slate-700 rounded-xl px-5 py-3"
      >
        <div className="flex items-center gap-2">
          <CheckCircle size={16} className="text-green-400" />
          {loading
            ? <Skeleton className="h-4 w-16 bg-slate-700" />
            : <span className="text-sm text-slate-300"><span className="font-bold text-white">{inRatioCount}</span> In ratio</span>}
        </div>
        <div className="w-px h-4 bg-slate-700" />
        <div className="flex items-center gap-2">
          <AlertTriangle size={16} className="text-amber-400" />
          {loading
            ? <Skeleton className="h-4 w-16 bg-slate-700" />
            : <span className="text-sm text-slate-300"><span className="font-bold text-white">{warningCount}</span> Watch</span>}
        </div>
        <div className="w-px h-4 bg-slate-700" />
        <div className="flex items-center gap-2">
          <XCircle size={16} className="text-red-400" />
          {loading
            ? <Skeleton className="h-4 w-16 bg-slate-700" />
            : <span className="text-sm text-slate-300"><span className="font-bold text-white">{outCount}</span> Out of ratio</span>}
        </div>
      </motion.div>

      {/* Room grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map(i => (
            <Skeleton key={i} className="h-64 w-full bg-slate-800 rounded-xl" />
          ))}
        </div>
      ) : rooms.length === 0 ? (
        <div className="text-center py-16 text-slate-400">No rooms found</div>
      ) : (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="grid grid-cols-1 md:grid-cols-2 gap-4"
        >
          {rooms.map(room => (
            <RoomCard
              key={room.room_id}
              room={room}
              onCallout={handleCallout}
            />
          ))}
        </motion.div>
      )}

      <CalloutModal
        room={calloutRoom}
        open={modalOpen}
        onClose={handleModalClose}
      />
    </div>
  )
}
