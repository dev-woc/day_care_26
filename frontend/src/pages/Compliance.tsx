import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { ShieldCheck, Play, Download, CheckCircle, AlertTriangle, XCircle } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { CertTracker } from '@/components/compliance/CertTracker'
import { api, type StaffWithCerts, type AuditEvent } from '@/lib/api'

interface AuditLogEntry {
  severity?: 'critical' | 'warning' | 'info'
  text: string
  icon: 'check' | 'warn' | 'error' | 'info'
}

const iconMap = {
  check: <CheckCircle size={14} className="text-green-400 flex-shrink-0" />,
  warn:  <AlertTriangle size={14} className="text-amber-400 flex-shrink-0" />,
  error: <XCircle size={14} className="text-red-400 flex-shrink-0" />,
  info:  <ShieldCheck size={14} className="text-slate-400 flex-shrink-0" />,
}

export default function Compliance() {
  const [staff, setStaff] = useState<StaffWithCerts[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'issues'>('all')
  const [auditing, setAuditing] = useState(false)
  const [auditLog, setAuditLog] = useState<AuditLogEntry[]>([])
  const [auditDone, setAuditDone] = useState(false)

  const fetchStaff = useCallback(async () => {
    try {
      const data = await api.getComplianceStaff()
      setStaff(data)
    } catch {
      // silent — table shows empty state
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void fetchStaff()
  }, [fetchStaff])

  function appendLog(entry: AuditLogEntry) {
    setAuditLog(prev => [...prev, entry])
  }

  async function handleRunAudit() {
    setAuditing(true)
    setAuditLog([])
    setAuditDone(false)

    try {
      for await (const event of api.streamAudit()) {
        handleAuditEvent(event)
        if (event.event === 'complete' || event.event === 'error') break
      }
    } catch (e) {
      appendLog({ text: `Stream error: ${String(e)}`, icon: 'error' })
    } finally {
      setAuditing(false)
      setAuditDone(true)
      // Refresh staff data to pick up any status changes
      await fetchStaff()
    }
  }

  function handleAuditEvent(event: AuditEvent) {
    switch (event.event) {
      case 'loaded':
        appendLog({ text: `Loaded ${event.staff_count} staff members`, icon: 'info' })
        break
      case 'calling_claude':
        appendLog({ text: event.message ?? 'Calling Claude AI...', icon: 'info' })
        break
      case 'parsed':
        appendLog({ text: `Claude found ${event.alerts_found} issues`, icon: 'info' })
        break
      case 'alert_saved':
        appendLog({
          severity: event.severity,
          text: `${event.severity?.toUpperCase()}: ${event.staff_name} — ${event.cert_type?.replace(/_/g, ' ')} (${event.days_until_expiry}d)`,
          icon: event.severity === 'critical' ? 'error' : event.severity === 'warning' ? 'warn' : 'info',
        })
        break
      case 'complete':
        appendLog({ text: `✓ Audit complete — ${event.alerts_generated} new alerts saved`, icon: 'check' })
        break
      case 'error':
        appendLog({ text: `Error: ${event.message}`, icon: 'error' })
        break
    }
  }

  async function handleExport() {
    try {
      const res = await fetch('/api/compliance/report')
      const text = await res.text()
      const blob = new Blob([text], { type: 'text/plain' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `compliance-report-${new Date().toISOString().split('T')[0]}.txt`
      a.click()
      URL.revokeObjectURL(url)
    } catch {
      // silent fail
    }
  }

  // Derived stats
  const issueCount = staff.filter(s =>
    s.certifications.some(c => c.status === 'expired' || c.status === 'expiring_soon')
  ).length
  const expiredCount = staff.flatMap(s => s.certifications).filter(c => c.status === 'expired').length
  const expiringCount = staff.flatMap(s => s.certifications).filter(c => c.status === 'expiring_soon').length

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -8 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex items-center justify-between"
      >
        <div>
          <h1 className="text-2xl font-semibold text-white">Compliance</h1>
          <p className="text-slate-400 mt-1">Staff certifications & licensing</p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            size="sm"
            onClick={() => void handleExport()}
            className="border-slate-600 text-slate-300 hover:bg-slate-700 hover:text-white"
          >
            <Download size={16} className="mr-2" />
            Export Report
          </Button>
          <Button
            size="sm"
            onClick={() => void handleRunAudit()}
            disabled={auditing}
            className="bg-indigo-600 hover:bg-indigo-500 text-white"
          >
            <Play size={16} className="mr-2" />
            {auditing ? 'Running Audit...' : 'Run Audit'}
          </Button>
        </div>
      </motion.div>

      {/* Summary stats */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.1 }}
        className="grid grid-cols-3 gap-4"
      >
        <Card className="bg-slate-800 border-slate-700">
          <CardContent className="pt-5 pb-5">
            <p className="text-xs text-slate-400 uppercase tracking-wide font-medium">Staff with Issues</p>
            {loading ? <Skeleton className="h-8 w-12 mt-1 bg-slate-700" /> : (
              <p className={`text-2xl font-bold mt-1 ${issueCount > 0 ? 'text-amber-400' : 'text-green-400'}`}>
                {issueCount}
              </p>
            )}
          </CardContent>
        </Card>
        <Card className="bg-slate-800 border-slate-700 border-l-4 border-l-red-500">
          <CardContent className="pt-5 pb-5">
            <p className="text-xs text-slate-400 uppercase tracking-wide font-medium">Expired</p>
            {loading ? <Skeleton className="h-8 w-12 mt-1 bg-slate-700" /> : (
              <p className={`text-2xl font-bold mt-1 ${expiredCount > 0 ? 'text-red-400' : 'text-white'}`}>
                {expiredCount}
              </p>
            )}
          </CardContent>
        </Card>
        <Card className="bg-slate-800 border-slate-700 border-l-4 border-l-amber-500">
          <CardContent className="pt-5 pb-5">
            <p className="text-xs text-slate-400 uppercase tracking-wide font-medium">Expiring Soon</p>
            {loading ? <Skeleton className="h-8 w-12 mt-1 bg-slate-700" /> : (
              <p className={`text-2xl font-bold mt-1 ${expiringCount > 0 ? 'text-amber-400' : 'text-white'}`}>
                {expiringCount}
              </p>
            )}
          </CardContent>
        </Card>
      </motion.div>

      {/* Audit log panel (visible while auditing or after) */}
      {(auditing || auditDone) && auditLog.length > 0 && (
        <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }}>
          <Card className="bg-slate-800 border-slate-700">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold text-white flex items-center gap-2">
                <ShieldCheck size={16} className="text-indigo-400" />
                {auditing ? 'Audit in progress...' : 'Audit complete'}
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="font-mono text-xs space-y-1 max-h-48 overflow-y-auto">
                {auditLog.map((entry, i) => (
                  <div key={i} className="flex items-start gap-2 text-slate-300">
                    {iconMap[entry.icon]}
                    <span>{entry.text}</span>
                  </div>
                ))}
                {auditing && (
                  <div className="flex items-center gap-2 text-slate-400">
                    <span className="animate-pulse">▌</span>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Cert tracker table */}
      <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.15 }}>
        <Card className="bg-slate-800 border-slate-700">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-base font-semibold text-white">
                Staff Certifications
              </CardTitle>
              <Tabs value={filter} onValueChange={v => setFilter(v as 'all' | 'issues')}>
                <TabsList className="bg-slate-700 h-8">
                  <TabsTrigger value="all" className="text-xs h-6 data-[state=active]:bg-slate-600">
                    All Staff ({staff.length})
                  </TabsTrigger>
                  <TabsTrigger value="issues" className="text-xs h-6 data-[state=active]:bg-slate-600">
                    Issues Only ({issueCount})
                  </TabsTrigger>
                </TabsList>
              </Tabs>
            </div>
          </CardHeader>
          <CardContent className="pt-0">
            <CertTracker staff={staff} loading={loading} issuesOnly={filter === 'issues'} />
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
