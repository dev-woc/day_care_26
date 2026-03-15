import { useState } from 'react'
import { Copy, CheckCircle, Phone } from 'lucide-react'
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { api, type RoomStatus, type CalloutResult } from '@/lib/api'

interface Props {
  room: RoomStatus | null
  open: boolean
  onClose: () => void
}

export function CalloutModal({ room, open, onClose }: Props) {
  const [selectedStaffId, setSelectedStaffId] = useState<string>('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<CalloutResult | null>(null)
  const [copied, setCopied] = useState(false)

  function handleClose() {
    setSelectedStaffId('')
    setResult(null)
    setCopied(false)
    onClose()
  }

  async function handleSubmit() {
    if (!selectedStaffId || !room) return
    setLoading(true)
    try {
      const today = new Date().toISOString().split('T')[0]
      const res = await api.reportCallout(selectedStaffId, today)
      setResult(res)
    } catch {
      // silent — result stays null
    } finally {
      setLoading(false)
    }
  }

  async function handleCopy() {
    if (!result) return
    await navigator.clipboard.writeText(result.draft_message)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  if (!room) return null

  return (
    <Dialog open={open} onOpenChange={handleClose}>
      <DialogContent className="bg-slate-800 border-slate-700 text-white max-w-md">
        <DialogHeader>
          <DialogTitle className="text-white">Report Call-Out — {room.name}</DialogTitle>
          <DialogDescription className="text-slate-400">
            Select the staff member who called out. We'll find available substitutes.
          </DialogDescription>
        </DialogHeader>

        {!result ? (
          <div className="space-y-4">
            {room.staff_on_floor.length === 0 ? (
              <p className="text-slate-400 text-sm">No staff currently on floor in this room.</p>
            ) : (
              <div className="space-y-2">
                {room.staff_on_floor.map(s => (
                  <button
                    key={s.id}
                    onClick={() => setSelectedStaffId(s.id)}
                    className={`w-full text-left px-3 py-2 rounded-lg text-sm border transition-colors ${
                      selectedStaffId === s.id
                        ? 'border-indigo-500 bg-indigo-950 text-indigo-300'
                        : 'border-slate-600 bg-slate-700 text-slate-300 hover:border-slate-500'
                    }`}
                  >
                    <span className="font-medium">{s.name}</span>
                    <span className="text-xs text-slate-400 ml-2 capitalize">
                      {s.role.replace(/_/g, ' ')}
                    </span>
                  </button>
                ))}
              </div>
            )}
            <div className="flex gap-2 pt-2">
              <Button
                variant="outline"
                className="flex-1 border-slate-600 text-slate-300 hover:bg-slate-700"
                onClick={handleClose}
              >
                Cancel
              </Button>
              <Button
                className="flex-1 bg-indigo-600 hover:bg-indigo-500 text-white"
                disabled={!selectedStaffId || loading}
                onClick={() => void handleSubmit()}
              >
                {loading ? 'Finding Subs...' : 'Report & Find Subs'}
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <p className="text-sm font-medium text-slate-300 mb-2">
                Available Substitutes ({result.substitute_options.length})
              </p>
              {result.substitute_options.length === 0 ? (
                <p className="text-slate-400 text-sm">No on-call substitutes available.</p>
              ) : (
                <div className="space-y-2">
                  {result.substitute_options.map(sub => (
                    <div key={sub.id} className="flex items-center justify-between px-3 py-2 rounded-lg bg-slate-700 border border-slate-600">
                      <div>
                        <p className="text-sm font-medium text-white">{sub.name}</p>
                        {sub.phone && (
                          <p className="text-xs text-slate-400 flex items-center gap-1 mt-0.5">
                            <Phone size={11} /> {sub.phone}
                          </p>
                        )}
                      </div>
                      <span className="text-xs text-green-400 bg-green-950 px-2 py-0.5 rounded border border-green-800">
                        On Call
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            <div>
              <div className="flex items-center justify-between mb-2">
                <p className="text-sm font-medium text-slate-300">Draft Message</p>
                <button
                  onClick={() => void handleCopy()}
                  className="flex items-center gap-1 text-xs text-slate-400 hover:text-slate-200 transition-colors"
                >
                  {copied
                    ? <><CheckCircle size={12} className="text-green-400" /> Copied</>
                    : <><Copy size={12} /> Copy</>}
                </button>
              </div>
              <div className="bg-slate-900 border border-slate-700 rounded-lg p-3 text-xs text-slate-300 leading-relaxed">
                {result.draft_message}
              </div>
            </div>

            <Button
              className="w-full border-slate-600 text-slate-300 hover:bg-slate-700"
              variant="outline"
              onClick={handleClose}
            >
              Done
            </Button>
          </div>
        )}
      </DialogContent>
    </Dialog>
  )
}
