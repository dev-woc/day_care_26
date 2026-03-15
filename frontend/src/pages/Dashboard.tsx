import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { Users, BookOpen, Bell, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { HealthRing } from '@/components/dashboard/HealthRing'
import { StatCard } from '@/components/dashboard/StatCard'
import { TopAlerts } from '@/components/dashboard/TopAlerts'
import { api, type DashboardData } from '@/lib/api'

function getGreeting() {
  const h = new Date().getHours()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
}

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07 } },
}
const item = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0, transition: { duration: 0.25 } },
}

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchData = useCallback(async () => {
    try {
      const d = await api.getDashboard()
      setData(d)
      setError(null)
    } catch {
      setError('Unable to load dashboard data. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void fetchData()
    const id = setInterval(() => { void fetchData() }, 60_000)
    return () => clearInterval(id)
  }, [fetchData])

  function handleAlertResolved(alertId: string) {
    if (!data) return
    const resolved = data.top_alerts.find(a => a.id === alertId)
    if (!resolved) return
    setData({
      ...data,
      top_alerts: data.top_alerts.filter(a => a.id !== alertId),
      alerts_summary: {
        ...data.alerts_summary,
        [resolved.severity]: Math.max(0, data.alerts_summary[resolved.severity] - 1),
      },
    })
  }

  const totalAlerts = data
    ? data.alerts_summary.critical + data.alerts_summary.warning + data.alerts_summary.info
    : 0

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      <motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
        <h1 className="text-2xl font-semibold text-white">
          {getGreeting()}{data ? `, ${data.director_name}` : ''}.
        </h1>
        <p className="text-slate-400 mt-1">Here's your center's status.</p>
      </motion.div>

      {error && (
        <div className="rounded-lg bg-red-950 border border-red-800 text-red-400 px-4 py-3 text-sm">
          {error}
        </div>
      )}

      <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-1 md:grid-cols-5 gap-4 items-start">
        <motion.div variants={item}>
          <Card className="bg-slate-800 border-slate-700 flex items-center justify-center py-6">
            <CardContent className="flex flex-col items-center gap-2 pt-0 pb-0">
              <HealthRing score={data?.health_score ?? 0} loading={loading} />
            </CardContent>
          </Card>
        </motion.div>

        <div className="md:col-span-4 grid grid-cols-2 gap-4">
          <motion.div variants={item}>
            <StatCard
              label="Today's Enrollment"
              value={loading || !data ? '—' : `${data.enrollment.enrolled}/${data.enrollment.licensed_capacity}`}
              sub={!loading && data ? `${data.enrollment.occupancy_pct}% capacity` : undefined}
              icon={BookOpen}
              iconColor="text-blue-400"
              loading={loading}
              status={
                !loading && data
                  ? data.enrollment.occupancy_pct >= 85 ? 'ok' : data.enrollment.occupancy_pct >= 70 ? 'warn' : 'critical'
                  : undefined
              }
            />
          </motion.div>

          <motion.div variants={item}>
            <StatCard
              label="Active Alerts"
              value={loading || !data ? '—' : totalAlerts}
              sub={!loading && data ? `${data.alerts_summary.critical} critical · ${data.alerts_summary.warning} warnings` : undefined}
              icon={Bell}
              iconColor="text-red-400"
              loading={loading}
              status={
                !loading && data
                  ? data.alerts_summary.critical > 0 ? 'critical' : data.alerts_summary.warning > 0 ? 'warn' : 'ok'
                  : undefined
              }
            />
          </motion.div>

          <motion.div variants={item}>
            <StatCard
              label="Staff on Duty"
              value={loading || !data ? '—' : `${data.staff_status.checked_in}/${data.staff_status.scheduled_today}`}
              sub={!loading && data ? `${data.staff_status.needed_for_current_enrollment} needed for current enrollment` : undefined}
              icon={Users}
              iconColor="text-green-400"
              loading={loading}
              status={
                !loading && data
                  ? data.staff_status.checked_in >= data.staff_status.needed_for_current_enrollment ? 'ok' : 'warn'
                  : undefined
              }
            />
          </motion.div>

          <motion.div variants={item}>
            <StatCard
              label="Occupancy Rate"
              value={loading || !data ? '—' : `${data.enrollment.occupancy_pct}%`}
              sub="Target: 85%+"
              icon={TrendingUp}
              iconColor="text-indigo-400"
              loading={loading}
            />
          </motion.div>
        </div>
      </motion.div>

      {!loading && data && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}>
          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="pt-4 pb-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-slate-400">Enrollment vs Capacity</span>
                <span className="text-sm text-white font-medium">{data.enrollment.enrolled} / {data.enrollment.licensed_capacity} children</span>
              </div>
              <Progress value={data.enrollment.occupancy_pct} className="h-2 bg-slate-700" />
              <div className="flex justify-between mt-1">
                <span className="text-xs text-slate-500">0</span>
                <span className="text-xs text-slate-500">Break-even: 85% ({Math.ceil(data.enrollment.licensed_capacity * 0.85)})</span>
                <span className="text-xs text-slate-500">{data.enrollment.licensed_capacity}</span>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}

      <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
        <Card className="bg-slate-800 border-slate-700">
          <CardHeader className="pb-3">
            <CardTitle className="text-base font-semibold text-white flex items-center justify-between">
              <span>Active Alerts</span>
              {!loading && data && totalAlerts > 3 && (
                <a href="/alerts" className="text-xs text-indigo-400 hover:text-indigo-300 font-normal">
                  View all {totalAlerts} →
                </a>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent className="pt-0">
            <TopAlerts alerts={data?.top_alerts ?? []} loading={loading} onResolve={handleAlertResolved} />
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
