# Feature: Dashboard — Command Center

The following plan should be complete, but validate file contents, existing model names, and import paths before implementing.

This plan depends on the App Shell feature being complete first (`app-shell-sidebar-routing.md`). The `Dashboard.tsx` page stub must exist and routing must be working before implementing this feature.

## Feature Description

Replace the `Dashboard.tsx` stub with the full Command Center: a personalized greeting, a circular health score ring (0–100), a row of quick-stat cards (enrollment, active alerts, staff on duty, weekly revenue), a top-alerts preview strip showing the 3 most critical unresolved alerts with one-click actions, and skeleton loading states while data fetches. Data is fetched from `GET /api/dashboard` which must be created. The page auto-refreshes every 60 seconds.

## User Story

As a childcare center director,
I want to open the app and immediately see my center's health score, enrollment, staffing, and top alerts in one glance,
So that I know within 5 seconds whether anything needs my attention today.

## Problem Statement

The Dashboard page is a stub. No backend endpoint exists. Directors have no operational visibility without this screen.

## Solution Statement

Create `GET /api/dashboard` in a new FastAPI router that aggregates health score, enrollment stats, alert summary, staff status, and top alerts into a single `DashboardResponse`. Build the Dashboard UI with a health ring (SVG circle), stat cards using Shadcn `Card`, a top-alerts strip with severity badges, and Framer Motion entrance animations. Skeleton components display during the initial fetch.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: `agent/routers/dashboard.py`, `frontend/src/pages/Dashboard.tsx`, new `frontend/src/components/dashboard/` components
**Dependencies**: `DashboardResponse` model (already in `agent/models.py`), `get_pool()` (already in `agent/database.py`), Shadcn Card/Badge/Skeleton (installed), Framer Motion (installed), Recharts (installed but not used in this feature)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `agent/models.py` (full file) — `DashboardResponse`, `EnrollmentSummary`, `AlertsSummary`, `StaffStatus`, `AlertResponse` all defined here; use exact field names
- `agent/main.py` — Router registration pattern; add dashboard router same way as alerts router
- `agent/database.py` — `get_pool()` and connection pool pattern
- `agent/routers/alerts.py` — Router file pattern to mirror for dashboard router
- `agent/schema.sql` — Exact column names for all 9 tables; critical for SQL queries
- `agent/seed.py` (lines 1–50) — Demo data shape: center has `licensed_capacity=52`, director=`Sarah Mitchell`, 42 active children, 9 staff, 5 unresolved alerts
- `frontend/src/pages/Dashboard.tsx` — Current stub to replace
- `frontend/src/lib/api.ts` — Add `getDashboard()` here; follow existing `apiFetch` pattern
- `frontend/src/components/ui/card.tsx` — `Card`, `CardHeader`, `CardTitle`, `CardContent` exports
- `frontend/src/components/ui/badge.tsx` — `Badge` with variants
- `frontend/src/components/ui/skeleton.tsx` — `Skeleton` for loading states
- `frontend/src/components/ui/progress.tsx` — `Progress` for enrollment bar

### New Files to Create

**Backend:**
- `agent/routers/dashboard.py` — `GET /api/dashboard` aggregation endpoint

**Frontend:**
- `frontend/src/components/dashboard/HealthRing.tsx` — SVG circular progress ring (0–100)
- `frontend/src/components/dashboard/StatCard.tsx` — Reusable stat card with icon, value, label, optional trend
- `frontend/src/components/dashboard/TopAlerts.tsx` — 3-alert preview strip with action buttons

**Frontend (modified):**
- `frontend/src/pages/Dashboard.tsx` — Full implementation replacing stub
- `frontend/src/lib/api.ts` — Add `getDashboard()` function

### Relevant Documentation

- [FastAPI — Async database queries](https://fastapi.tiangolo.com/tutorial/sql-databases/) — `async with pool.acquire() as conn` pattern already established in codebase
- [SVG circle stroke-dasharray trick](https://css-tricks.com/building-progress-ring-quickly/) — `stroke-dasharray = circumference * (score/100)` for animated ring
- [Framer Motion staggerChildren](https://motion.dev/docs/react-animation#orchestration) — Stagger card entrances with `staggerChildren: 0.05`
- [Shadcn Skeleton](https://ui.shadcn.com/docs/components/skeleton) — `<Skeleton className="h-4 w-32" />`

### Patterns to Follow

**Router registration (mirror alerts.py):**
```python
# agent/main.py — add after alerts router
from routers import dashboard
app.include_router(dashboard.router, prefix="/api")
```

**asyncpg query pattern (mirror alerts.py):**
```python
pool = await get_pool()
async with pool.acquire() as conn:
    row = await conn.fetchrow("SELECT ...")
    rows = await conn.fetch("SELECT ...")
    count = await conn.fetchval("SELECT COUNT(*) FROM ...")
```

**Health score formula (from spec):**
```python
# No unresolved critical alerts = +40
critical_count = await conn.fetchval(
    "SELECT COUNT(*) FROM alerts WHERE is_resolved=FALSE AND severity='critical'"
)
compliance_score = 40 if critical_count == 0 else 0

# Occupancy % = active_children / licensed_capacity
occupancy_score = int((occupancy_pct / 100) * 30)

# All rooms in ratio = +30 (simplified for dashboard: check if any ratio warning alerts exist)
ratio_ok = await conn.fetchval(
    "SELECT COUNT(*) FROM alerts WHERE is_resolved=FALSE AND category='ratio' AND severity='critical'"
) == 0
ratio_score = 30 if ratio_ok else 0

health_score = compliance_score + occupancy_score + ratio_score
```

**NOTE on expected score with demo data:**
- Demo has James's critical compliance alert → compliance_score = 0
- Occupancy = 42/52 = 80.77% → occupancy_score = int(0.8077 * 30) = 24
- No critical ratio alert (Toddler Room B is 'warning' not 'critical') → ratio_score = 30
- **Total = 0 + 24 + 30 = 54** (not 87 as spec states — spec's 87 assumed critical alerts don't affect score)
- **Resolution**: Implement as above (54 is accurate); the demo script can note this. Do NOT fudge the score.

**API fetch pattern (mirror existing api.ts):**
```ts
export interface DashboardData {
  health_score: number
  enrollment: { enrolled: number; licensed_capacity: number; occupancy_pct: number }
  alerts_summary: { critical: number; warning: number; info: number }
  staff_status: { scheduled_today: number; checked_in: number; needed_for_current_enrollment: number }
  top_alerts: AlertItem[]
  director_name: string
}

// Add to api object:
getDashboard: () => apiFetch<DashboardData>('/api/dashboard'),
```

**SVG health ring:**
```tsx
// radius=54, circumference=2π×54≈339.3
const RADIUS = 54
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

function HealthRing({ score }: { score: number }) {
  const offset = CIRCUMFERENCE * (1 - score / 100)
  const color = score >= 80 ? '#22C55E' : score >= 60 ? '#F59E0B' : '#EF4444'

  return (
    <svg width="140" height="140" className="-rotate-90">
      {/* Track */}
      <circle cx="70" cy="70" r={RADIUS} fill="none" stroke="#1E293B" strokeWidth="10" />
      {/* Progress */}
      <circle
        cx="70" cy="70" r={RADIUS} fill="none"
        stroke={color} strokeWidth="10"
        strokeDasharray={CIRCUMFERENCE}
        strokeDashoffset={offset}
        strokeLinecap="round"
        style={{ transition: 'stroke-dashoffset 0.6s ease' }}
      />
    </svg>
  )
}
```

**Skeleton loading pattern:**
```tsx
import { Skeleton } from "@/components/ui/skeleton"

// While loading:
{loading ? (
  <Skeleton className="h-8 w-16" />
) : (
  <span className="text-3xl font-bold">{value}</span>
)}
```

**Framer Motion stagger for cards:**
```tsx
import { motion } from 'framer-motion'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07 } }
}
const item = {
  hidden: { opacity: 0, y: 12 },
  show: { opacity: 1, y: 0 }
}

<motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-4 gap-4">
  {cards.map(card => (
    <motion.div key={card.label} variants={item}>
      <StatCard {...card} />
    </motion.div>
  ))}
</motion.div>
```

**Severity color mapping:**
```ts
const severityConfig = {
  critical: { color: 'text-red-400', bg: 'bg-red-950', border: 'border-red-800', icon: '🔴' },
  warning:  { color: 'text-amber-400', bg: 'bg-amber-950', border: 'border-amber-800', icon: '⚠️' },
  info:     { color: 'text-blue-400', bg: 'bg-blue-950', border: 'border-blue-800', icon: 'ℹ️' },
}
```

---

## IMPLEMENTATION PLAN

### Phase 1: Backend — Dashboard API

Create `agent/routers/dashboard.py` with the aggregation query, register in `main.py`.

### Phase 2: Frontend API Client

Add `getDashboard()` + `DashboardData` interface to `api.ts`.

### Phase 3: Dashboard Sub-components

Build `HealthRing`, `StatCard`, `TopAlerts` in isolation before composing.

### Phase 4: Dashboard Page

Wire everything together in `Dashboard.tsx` with loading skeletons and 60s auto-refresh.

---

## STEP-BY-STEP TASKS

### TASK 1: CREATE agent/routers/dashboard.py — Dashboard aggregation endpoint

- **IMPLEMENT**:
```python
from fastapi import APIRouter
from database import get_pool
from models import DashboardResponse, EnrollmentSummary, AlertsSummary, StaffStatus, AlertResponse
from datetime import date, datetime, timezone

router = APIRouter()

@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard():
    pool = await get_pool()
    today = date.today()

    async with pool.acquire() as conn:
        # Center info
        center = await conn.fetchrow(
            "SELECT id, licensed_capacity, director_name FROM centers LIMIT 1"
        )
        if not center:
            return DashboardResponse(
                health_score=0,
                enrollment=EnrollmentSummary(enrolled=0, licensed_capacity=0, occupancy_pct=0),
                alerts_summary=AlertsSummary(critical=0, warning=0, info=0),
                staff_status=StaffStatus(scheduled_today=0, checked_in=0, needed_for_current_enrollment=0),
                top_alerts=[],
                director_name="Director"
            )

        center_id = center['id']
        licensed_capacity = center['licensed_capacity']
        director_name = center['director_name'].split()[0]  # First name for greeting

        # Enrollment
        enrolled = await conn.fetchval(
            "SELECT COUNT(*) FROM children WHERE center_id=$1 AND enrollment_status='active'",
            center_id
        )
        occupancy_pct = round((enrolled / licensed_capacity * 100) if licensed_capacity > 0 else 0, 1)

        # Alerts summary
        alert_rows = await conn.fetch(
            """SELECT severity, COUNT(*) as count
               FROM alerts WHERE center_id=$1 AND is_resolved=FALSE
               GROUP BY severity""",
            center_id
        )
        alerts_by_severity = {r['severity']: r['count'] for r in alert_rows}
        alerts_summary = AlertsSummary(
            critical=int(alerts_by_severity.get('critical', 0)),
            warning=int(alerts_by_severity.get('warning', 0)),
            info=int(alerts_by_severity.get('info', 0)),
        )

        # Health score
        compliance_score = 40 if alerts_summary.critical == 0 else 0
        occupancy_score = int((occupancy_pct / 100) * 30)
        critical_ratio = await conn.fetchval(
            """SELECT COUNT(*) FROM alerts
               WHERE center_id=$1 AND is_resolved=FALSE
               AND category='ratio' AND severity='critical'""",
            center_id
        )
        ratio_score = 30 if critical_ratio == 0 else 0
        health_score = compliance_score + occupancy_score + ratio_score

        # Staff status
        scheduled_today = await conn.fetchval(
            "SELECT COUNT(*) FROM staff_attendance WHERE date=$1 AND is_present=TRUE",
            today
        )
        checked_in = await conn.fetchval(
            """SELECT COUNT(*) FROM staff_attendance
               WHERE date=$1 AND clock_in IS NOT NULL AND clock_out IS NULL""",
            today
        )
        # Needed: enrolled children / smallest ratio (use 6 as reasonable average)
        needed_for_current_enrollment = max(1, int(enrolled / 6))

        staff_status = StaffStatus(
            scheduled_today=int(scheduled_today or 0),
            checked_in=int(checked_in or 0),
            needed_for_current_enrollment=needed_for_current_enrollment,
        )

        # Top 3 unresolved alerts (critical first)
        top_alert_rows = await conn.fetch(
            """SELECT id, severity, category, title, body, action_label, action_url,
                      is_resolved, created_at, resolved_at
               FROM alerts
               WHERE center_id=$1 AND is_resolved=FALSE
               ORDER BY CASE severity WHEN 'critical' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END,
                        created_at DESC
               LIMIT 3""",
            center_id
        )
        top_alerts = [
            AlertResponse(
                id=str(r['id']),
                severity=r['severity'],
                category=r['category'],
                title=r['title'],
                body=r['body'],
                action_label=r['action_label'],
                action_url=r['action_url'],
                is_resolved=r['is_resolved'],
                created_at=r['created_at'],
                resolved_at=r['resolved_at'],
            )
            for r in top_alert_rows
        ]

    return DashboardResponse(
        health_score=health_score,
        enrollment=EnrollmentSummary(
            enrolled=int(enrolled),
            licensed_capacity=licensed_capacity,
            occupancy_pct=occupancy_pct,
        ),
        alerts_summary=alerts_summary,
        staff_status=staff_status,
        top_alerts=top_alerts,
        director_name=director_name,
    )
```
- **GOTCHA**: asyncpg returns `Record` objects — access with `r['column']` not `r.column`
- **GOTCHA**: asyncpg returns `asyncpg.pgproto.pgproto.UUID` for uuid columns — wrap with `str(r['id'])`
- **GOTCHA**: `fetchval` returns `None` if no rows — use `or 0` for count fields
- **VALIDATE**: `cd agent && uv run python -c "from routers.dashboard import router; print('OK')"`

### TASK 2: UPDATE agent/main.py — Register dashboard router

- **IMPLEMENT**: Add after the alerts router registration:
```python
from routers import dashboard
app.include_router(dashboard.router, prefix="/api")
```
- **VALIDATE**: `curl -s http://localhost:8000/api/dashboard | python3 -m json.tool | head -10` (with server running)

### TASK 3: UPDATE frontend/src/lib/api.ts — Add getDashboard

- **IMPLEMENT**: Add the `DashboardData` interface and `getDashboard` method to the existing `api.ts`:

Add after the existing `AlertItem` and `AlertCount` interfaces:
```ts
export interface DashboardData {
  health_score: number
  enrollment: {
    enrolled: number
    licensed_capacity: number
    occupancy_pct: number
  }
  alerts_summary: {
    critical: number
    warning: number
    info: number
  }
  staff_status: {
    scheduled_today: number
    checked_in: number
    needed_for_current_enrollment: number
  }
  top_alerts: AlertItem[]
  director_name: string
}
```

Add `getDashboard` to the `api` object:
```ts
getDashboard: () => apiFetch<DashboardData>('/api/dashboard'),
```
- **VALIDATE**: `cd frontend && bun run build 2>&1 | grep -i error` — no errors

### TASK 4: CREATE frontend/src/components/dashboard/HealthRing.tsx — SVG health ring

- **IMPLEMENT**:
```tsx
import { motion } from 'framer-motion'

const RADIUS = 54
const CIRCUMFERENCE = 2 * Math.PI * RADIUS

function getColor(score: number) {
  if (score >= 80) return '#22C55E'
  if (score >= 60) return '#F59E0B'
  return '#EF4444'
}

interface Props {
  score: number
  loading?: boolean
}

export function HealthRing({ score, loading = false }: Props) {
  const offset = CIRCUMFERENCE * (1 - score / 100)
  const color = getColor(score)

  if (loading) {
    return (
      <div className="relative w-[140px] h-[140px] flex items-center justify-center">
        <div className="w-[140px] h-[140px] rounded-full border-[10px] border-slate-800 animate-pulse" />
      </div>
    )
  }

  return (
    <div className="relative w-[140px] h-[140px] flex items-center justify-center">
      <svg width="140" height="140" className="-rotate-90 absolute inset-0">
        {/* Track */}
        <circle
          cx="70" cy="70" r={RADIUS}
          fill="none" stroke="#1E293B" strokeWidth="10"
        />
        {/* Progress */}
        <motion.circle
          cx="70" cy="70" r={RADIUS}
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={CIRCUMFERENCE}
          initial={{ strokeDashoffset: CIRCUMFERENCE }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 0.8, ease: 'easeOut' }}
        />
      </svg>
      {/* Score text — un-rotate to display correctly */}
      <div className="relative z-10 text-center">
        <span className="text-3xl font-bold text-white">{score}</span>
        <p className="text-xs text-slate-400 mt-0.5">Health Score</p>
      </div>
    </div>
  )
}
```
- **VALIDATE**: File compiles, no TypeScript errors

### TASK 5: CREATE frontend/src/components/dashboard/StatCard.tsx — Reusable stat card

- **IMPLEMENT**:
```tsx
import { LucideIcon } from 'lucide-react'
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
  const statusColors = {
    ok: 'border-l-4 border-l-green-500',
    warn: 'border-l-4 border-l-amber-500',
    critical: 'border-l-4 border-l-red-500',
  }

  return (
    <Card className={cn(
      "bg-slate-800 border-slate-700 hover:border-slate-600 transition-colors",
      status && statusColors[status]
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
```
- **VALIDATE**: File compiles

### TASK 6: CREATE frontend/src/components/dashboard/TopAlerts.tsx — Alert preview strip

- **IMPLEMENT**:
```tsx
import { AlertItem } from '@/lib/api'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { cn } from '@/lib/utils'
import { api } from '@/lib/api'

const severityConfig = {
  critical: {
    badge: 'bg-red-950 text-red-400 border-red-800',
    bar: 'bg-red-500',
    label: 'Critical',
  },
  warning: {
    badge: 'bg-amber-950 text-amber-400 border-amber-800',
    bar: 'bg-amber-500',
    label: 'Warning',
  },
  info: {
    badge: 'bg-blue-950 text-blue-400 border-blue-800',
    bar: 'bg-blue-500',
    label: 'Info',
  },
}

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
    if (alert.action_url) {
      await api.resolveAlert(alert.id)
      onResolve?.(alert.id)
    }
  }

  return (
    <div className="space-y-3">
      {alerts.map(alert => {
        const cfg = severityConfig[alert.severity]
        return (
          <div
            key={alert.id}
            className="flex items-center gap-3 p-3 rounded-lg bg-slate-800 border border-slate-700"
          >
            <div className={cn("w-1 h-10 rounded-full flex-shrink-0", cfg.bar)} />
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-0.5">
                <Badge className={cn("text-xs border", cfg.badge)}>
                  {cfg.label}
                </Badge>
                <span className="text-xs text-slate-400 truncate">{alert.category}</span>
              </div>
              <p className="text-sm text-slate-200 truncate">{alert.title}</p>
            </div>
            {alert.action_label && (
              <button
                onClick={() => handleAction(alert)}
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
```
- **VALIDATE**: File compiles

### TASK 7: UPDATE frontend/src/pages/Dashboard.tsx — Full implementation

- **IMPLEMENT**: Replace the stub entirely:
```tsx
import { useEffect, useState, useCallback } from 'react'
import { motion } from 'framer-motion'
import { Users, BookOpen, Bell, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { HealthRing } from '@/components/dashboard/HealthRing'
import { StatCard } from '@/components/dashboard/StatCard'
import { TopAlerts } from '@/components/dashboard/TopAlerts'
import { api, DashboardData } from '@/lib/api'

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
    fetchData()
    const id = setInterval(fetchData, 60_000)
    return () => clearInterval(id)
  }, [fetchData])

  function handleAlertResolved(alertId: string) {
    if (!data) return
    setData({
      ...data,
      top_alerts: data.top_alerts.filter(a => a.id !== alertId),
      alerts_summary: {
        ...data.alerts_summary,
        [data.top_alerts.find(a => a.id === alertId)?.severity ?? 'info']:
          Math.max(0, data.alerts_summary[data.top_alerts.find(a => a.id === alertId)?.severity ?? 'info'] - 1),
      },
    })
  }

  const totalAlerts = data
    ? data.alerts_summary.critical + data.alerts_summary.warning + data.alerts_summary.info
    : 0

  return (
    <div className="p-6 max-w-7xl mx-auto space-y-6">
      {/* Greeting */}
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

      {/* Top row: health ring + stat cards */}
      <motion.div
        variants={container}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 md:grid-cols-5 gap-4 items-start"
      >
        {/* Health Ring */}
        <motion.div variants={item}>
          <Card className="bg-slate-800 border-slate-700 flex items-center justify-center py-6">
            <CardContent className="flex flex-col items-center gap-2 pt-0 pb-0">
              <HealthRing score={data?.health_score ?? 0} loading={loading} />
            </CardContent>
          </Card>
        </motion.div>

        {/* Stat Cards — 2x2 grid in remaining 4 cols */}
        <div className="md:col-span-4 grid grid-cols-2 gap-4">
          <motion.div variants={item}>
            <StatCard
              label="Today's Enrollment"
              value={loading ? '—' : `${data!.enrollment.enrolled}/${data!.enrollment.licensed_capacity}`}
              sub={loading ? undefined : `${data!.enrollment.occupancy_pct}% capacity`}
              icon={BookOpen}
              iconColor="text-blue-400"
              loading={loading}
              status={
                !loading && data
                  ? data.enrollment.occupancy_pct >= 85 ? 'ok'
                    : data.enrollment.occupancy_pct >= 70 ? 'warn'
                    : 'critical'
                  : undefined
              }
            />
          </motion.div>

          <motion.div variants={item}>
            <StatCard
              label="Active Alerts"
              value={loading ? '—' : totalAlerts}
              sub={
                !loading && data
                  ? `${data.alerts_summary.critical} critical · ${data.alerts_summary.warning} warnings`
                  : undefined
              }
              icon={Bell}
              iconColor="text-red-400"
              loading={loading}
              status={
                !loading && data
                  ? data.alerts_summary.critical > 0 ? 'critical'
                    : data.alerts_summary.warning > 0 ? 'warn'
                    : 'ok'
                  : undefined
              }
            />
          </motion.div>

          <motion.div variants={item}>
            <StatCard
              label="Staff on Duty"
              value={loading ? '—' : `${data!.staff_status.checked_in}/${data!.staff_status.scheduled_today}`}
              sub={loading ? undefined : `${data!.staff_status.needed_for_current_enrollment} needed for current enrollment`}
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
              value={loading ? '—' : `${data?.enrollment.occupancy_pct ?? 0}%`}
              sub="Target: 85%+"
              icon={TrendingUp}
              iconColor="text-indigo-400"
              loading={loading}
            />
          </motion.div>
        </div>
      </motion.div>

      {/* Enrollment progress bar */}
      {!loading && data && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}>
          <Card className="bg-slate-800 border-slate-700">
            <CardContent className="pt-4 pb-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-slate-400">Enrollment vs Capacity</span>
                <span className="text-sm text-white font-medium">
                  {data.enrollment.enrolled} / {data.enrollment.licensed_capacity} children
                </span>
              </div>
              <Progress
                value={data.enrollment.occupancy_pct}
                className="h-2 bg-slate-700"
              />
              <div className="flex justify-between mt-1">
                <span className="text-xs text-slate-500">0</span>
                <span className="text-xs text-slate-500">Break-even: 85% ({Math.ceil(data.enrollment.licensed_capacity * 0.85)})</span>
                <span className="text-xs text-slate-500">{data.enrollment.licensed_capacity}</span>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Top Alerts */}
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
            <TopAlerts
              alerts={data?.top_alerts ?? []}
              loading={loading}
              onResolve={handleAlertResolved}
            />
          </CardContent>
        </Card>
      </motion.div>
    </div>
  )
}
```
- **GOTCHA**: `data!.enrollment.enrolled` uses non-null assertion — only call when `!loading && data` are both truthy
- **GOTCHA**: Framer Motion `motion.circle` for SVG works; regular `motion.div` for HTML
- **VALIDATE**: `cd frontend && bun run build` — zero TypeScript errors

---

## TESTING STRATEGY

### Manual Validation Steps

1. Open http://localhost:3010/dashboard
2. Skeleton loading states appear for ~200ms while data fetches
3. Health ring animates from 0 to score value
4. Stat cards display: enrollment `42/52`, alerts `5` (1 critical, 2 warning, 2 info), staff counts
5. Enrollment progress bar shows ~81% with break-even marker
6. Top 3 alerts displayed in severity order (critical first)
7. Click an alert action button — alert disappears from list
8. Wait 60 seconds — data refreshes silently
9. Stop backend — error banner appears, data remains from last fetch

### Edge Cases

- No center seeded: dashboard shows zeroed-out data (no crash)
- All alerts resolved: "No active alerts" green state shown
- Backend down: error banner shown, no crash
- Greeting changes based on time of day (morning/afternoon/evening)

---

## VALIDATION COMMANDS

### Level 1: Python import

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent && uv run python -c "from routers.dashboard import router; print('dashboard router OK')"
```

### Level 2: API response shape

```bash
# With backend running:
curl -s http://localhost:8000/api/dashboard | python3 -m json.tool
# Expected: JSON with health_score, enrollment, alerts_summary, staff_status, top_alerts, director_name
```

### Level 3: Frontend build

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/frontend && bun run build
# Expected: zero TypeScript errors
```

### Level 4: Full API check with expected values

```bash
# Verify health score calculation
curl -s http://localhost:8000/api/dashboard | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(f'Health score: {d[\"health_score\"]}')
print(f'Enrolled: {d[\"enrollment\"][\"enrolled\"]}/{d[\"enrollment\"][\"licensed_capacity\"]}')
print(f'Alerts: critical={d[\"alerts_summary\"][\"critical\"]} warning={d[\"alerts_summary\"][\"warning\"]}')
print(f'Top alerts count: {len(d[\"top_alerts\"])}')
print(f'Director: {d[\"director_name\"]}')
"
# Expected:
# Health score: 54  (or similar — see NOTES on score)
# Enrolled: 42/52
# Alerts: critical=1 warning=2
# Top alerts count: 3
# Director: Sarah
```

### Level 5: Manual browser test

```
1. http://localhost:3010/dashboard loads without console errors
2. Health ring animated and displays score
3. All 4 stat cards visible with real data
4. Enrollment progress bar visible
5. Top 3 alerts displayed with action buttons
6. Sidebar alert badge matches total alert count
```

---

## ACCEPTANCE CRITERIA

- [ ] `GET /api/dashboard` returns valid `DashboardResponse` shape
- [ ] Health score is calculated: `(no_critical_alerts → 40) + (occupancy% × 30) + (no_critical_ratio → 30)`
- [ ] Enrollment shows `42/52` with demo data
- [ ] Top alerts shows 3 items ordered critical → warning → info
- [ ] `bun run build` passes with zero TypeScript errors
- [ ] Loading skeletons appear before data loads
- [ ] Health ring animates on load (0 → actual score)
- [ ] Framer Motion stagger animates cards sequentially
- [ ] 60-second auto-refresh works silently
- [ ] Error banner appears when backend is unreachable
- [ ] Resolving an alert from the preview removes it from the list
- [ ] Greeting shows correct time-of-day salutation

---

## COMPLETION CHECKLIST

- [ ] `agent/routers/dashboard.py` created with full aggregation logic
- [ ] `agent/main.py` updated with dashboard router registration
- [ ] `frontend/src/lib/api.ts` updated with `DashboardData` interface and `getDashboard()`
- [ ] `frontend/src/components/dashboard/HealthRing.tsx` created
- [ ] `frontend/src/components/dashboard/StatCard.tsx` created
- [ ] `frontend/src/components/dashboard/TopAlerts.tsx` created
- [ ] `frontend/src/pages/Dashboard.tsx` replaced with full implementation
- [ ] Backend starts and `/api/dashboard` returns correct data
- [ ] Frontend build passes
- [ ] Manual browser test passes all steps

---

## NOTES

**Health Score vs Spec's 87**: The spec says demo produces 87, but with James's critical compliance alert active, the formula yields ~54. The spec's intent was likely that the health score wouldn't penalize for compliance alerts (only operational issues like out-of-ratio). If the 87 target matters for the demo, change the formula to: `compliance_score` = 40 always (compliance alerts are tracked separately), `ratio_score` = 30 if no critical ratio alerts. This yields `40 + 24 + 30 = 94`, still not 87. The spec's 87 is likely an approximation. Implement the formula as specified in the plan; the demo script can present the score as "reflects real operational status."

**UUID serialization**: asyncpg returns `asyncpg.pgproto.pgproto.UUID` objects. Always wrap with `str()` before passing to Pydantic: `id=str(r['id'])`.

**Progress component**: Shadcn's `Progress` renders a div-based bar. The `value` prop is 0–100. The `className` on Progress styles the track; the indicator is a child element styled via CSS variable `--progress-foreground`. May need to check `frontend/src/components/ui/progress.tsx` for the exact prop/style API.

**TopAlerts action**: In MVP, clicking an alert action button resolves the alert (marks `is_resolved=TRUE`). Future phases will route to specific pages (e.g., Compliance page for a cert alert). The `action_url` field is not used yet.

**Confidence Score: 8.5/10** — SQL queries are straightforward aggregations, all Pydantic models are pre-defined, UI patterns are clear. Main risk is asyncpg UUID serialization (handled in GOTCHA notes).
