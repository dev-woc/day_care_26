# Feature: App Shell — Sidebar Navigation & Routing

The following plan should be complete, but validate file contents and import paths before implementing.

Pay special attention to the `@/` alias (maps to `frontend/src/`), React Router v7 API, and the dark theme color tokens defined in `index.css`. Do NOT use relative imports — always use `@/`.

## Feature Description

Replace the placeholder `App.tsx` with a full application shell: a persistent left sidebar with navigation links, a top header bar, and React Router-based routing to five page placeholders. The sidebar shows the center name, nav items with icons and active state highlighting, an unread alert badge count on the Alerts item, and Settings/Help links at the bottom. All five pages (Dashboard, Compliance, Ratios, Reports, Alerts) render as empty shells ready for feature implementation.

## User Story

As a childcare center director,
I want a persistent sidebar navigation that lets me move between all five modules,
So that I can quickly access any part of the system without losing my place.

## Problem Statement

`App.tsx` is a placeholder with no routing or navigation. No pages exist. The app is unusable until a navigable shell is in place.

## Solution Statement

Install React Router, wire five routes in `App.tsx`, create a `MainLayout` component (sidebar + content area), create five page stub components, and fetch the unread alert count from `/api/alerts` for the badge. Use Lucide icons, Shadcn `Badge` and `Separator`, and Framer Motion for subtle sidebar entrance.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Low-Medium
**Primary Systems Affected**: `frontend/src/App.tsx`, new `layout/` components, new `pages/` stubs, `agent/routers/alerts.py` (alert count endpoint)
**Dependencies**: react-router-dom v7 (installed), lucide-react (installed), framer-motion (installed), Shadcn badge + separator (installed)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `frontend/src/App.tsx` — current placeholder to replace
- `frontend/src/main.tsx` — entry point; do NOT modify
- `frontend/src/index.css` — CSS variable definitions for color tokens
- `frontend/src/lib/utils.ts` — `cn()` utility for className merging
- `frontend/src/components/ui/badge.tsx` — Badge component for alert count
- `frontend/src/components/ui/separator.tsx` — Separator for sidebar dividers
- `frontend/src/components/ui/skeleton.tsx` — Loading state pattern
- `agent/main.py` — FastAPI app; register new alerts router here
- `agent/models.py` — `AlertResponse`, `Severity` types already defined
- `agent/database.py` — `get_pool()` pattern for DB access in routers

### New Files to Create

**Frontend:**
- `frontend/src/components/layout/Sidebar.tsx` — persistent left sidebar
- `frontend/src/components/layout/MainLayout.tsx` — sidebar + content area wrapper
- `frontend/src/pages/Dashboard.tsx` — page stub (replaced in next feature)
- `frontend/src/pages/Compliance.tsx` — page stub
- `frontend/src/pages/Ratios.tsx` — page stub
- `frontend/src/pages/Reports.tsx` — page stub
- `frontend/src/pages/Alerts.tsx` — page stub
- `frontend/src/lib/api.ts` — typed API client with `getAlertCount()`

**Backend:**
- `agent/routers/alerts.py` — `GET /api/alerts/count` endpoint (unread count only, for badge)

### Relevant Documentation

- [React Router v7 — BrowserRouter + Routes](https://reactrouter.com/home) — v7 uses same `<BrowserRouter>`, `<Routes>`, `<Route>`, `<Link>`, `<NavLink>`, `useLocation` API as v6
- [Lucide React icons](https://lucide.dev/icons/) — `LayoutDashboard`, `ShieldCheck`, `Users`, `FileText`, `Bell`, `Settings`, `HelpCircle`, `ChevronRight`
- [Framer Motion — initial/animate](https://motion.dev/docs/react-animation) — `motion.div` with `initial={{ x: -20, opacity: 0 }} animate={{ x: 0, opacity: 1 }}`

### Patterns to Follow

**Import alias — always `@/` not relative:**
```ts
import { cn } from "@/lib/utils"
import { Badge } from "@/components/ui/badge"
```

**Color tokens from index.css (use these, not raw hex):**
- Background: `bg-background` (slate-950)
- Card/sidebar: `bg-card` or `bg-slate-900`
- Active nav item: `bg-accent` or `bg-slate-800`
- Primary/indigo: `text-primary` or `text-indigo-400`
- Muted text: `text-muted-foreground`
- Border: `border-border`

**NavLink active state pattern (React Router v7):**
```tsx
import { NavLink } from "react-router-dom"

<NavLink
  to="/dashboard"
  className={({ isActive }) =>
    cn(
      "flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors",
      isActive
        ? "bg-slate-800 text-white"
        : "text-slate-400 hover:bg-slate-800 hover:text-white"
    )
  }
>
  <LayoutDashboard size={18} />
  Dashboard
</NavLink>
```

**Async data fetch in React component:**
```tsx
const [alertCount, setAlertCount] = useState(0)

useEffect(() => {
  fetch('/api/alerts/count')
    .then(r => r.json())
    .then(d => setAlertCount(d.count))
    .catch(() => {}) // silent fail — badge just shows 0
}, [])
```

**FastAPI router registration pattern:**
```python
# agent/main.py
from routers import alerts
app.include_router(alerts.router, prefix="/api")
```

**FastAPI router file pattern:**
```python
# agent/routers/alerts.py
from fastapi import APIRouter
from database import get_pool

router = APIRouter()

@router.get("/alerts/count")
async def get_alert_count():
    pool = await get_pool()
    async with pool.acquire() as conn:
        count = await conn.fetchval(
            "SELECT COUNT(*) FROM alerts WHERE is_resolved = FALSE"
        )
    return {"count": count}
```

**Framer Motion sidebar entrance:**
```tsx
import { motion } from "framer-motion"

<motion.aside
  initial={{ x: -20, opacity: 0 }}
  animate={{ x: 0, opacity: 1 }}
  transition={{ duration: 0.2 }}
  className="w-64 h-screen bg-slate-900 border-r border-slate-800 flex flex-col"
>
```

---

## IMPLEMENTATION PLAN

### Phase 1: Backend — Alert Count Endpoint

Create the one backend endpoint this feature needs.

### Phase 2: API Client

Create `frontend/src/lib/api.ts` with the typed `getAlertCount()` function.

### Phase 3: Layout Components

Build `Sidebar.tsx` and `MainLayout.tsx`.

### Phase 4: Page Stubs

Create five minimal page components.

### Phase 5: Wire App.tsx

Replace placeholder with `BrowserRouter` + `Routes` + `MainLayout`.

---

## STEP-BY-STEP TASKS

### TASK 1: CREATE agent/routers/alerts.py — Alert count endpoint

- **IMPLEMENT**:
```python
from fastapi import APIRouter
from database import get_pool

router = APIRouter()

@router.get("/alerts/count")
async def get_alert_count():
    pool = await get_pool()
    async with pool.acquire() as conn:
        count = await conn.fetchval(
            "SELECT COUNT(*) FROM alerts WHERE is_resolved = FALSE"
        )
    return {"count": int(count)}

@router.get("/alerts")
async def get_alerts(severity: str | None = None, resolved: bool = False):
    pool = await get_pool()
    async with pool.acquire() as conn:
        query = """
            SELECT id, severity, category, title, body, action_label,
                   action_url, is_resolved, created_at, resolved_at
            FROM alerts
            WHERE center_id = (SELECT id FROM centers LIMIT 1)
              AND is_resolved = $1
        """
        params = [resolved]
        if severity:
            query += " AND severity = $2"
            params.append(severity)
        query += " ORDER BY CASE severity WHEN 'critical' THEN 1 WHEN 'warning' THEN 2 ELSE 3 END, created_at DESC"
        rows = await conn.fetch(query, *params)
    return [dict(r) for r in rows]

@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    from datetime import datetime, timezone
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE alerts SET is_resolved = TRUE, resolved_at = $1 WHERE id = $2",
            datetime.now(timezone.utc), alert_id
        )
    return {"resolved_at": datetime.now(timezone.utc).isoformat()}
```
- **VALIDATE**: `cd agent && uv run python -c "from routers.alerts import router; print('OK')"`

### TASK 2: UPDATE agent/main.py — Register alerts router

- **IMPLEMENT**: Add after the CORS middleware setup, before the route definitions:
```python
from routers import alerts
app.include_router(alerts.router, prefix="/api")
```
- **GOTCHA**: Add the import at the top of the file alongside other imports, and `app.include_router` after `app.add_middleware`
- **VALIDATE**: `curl http://localhost:8000/api/alerts/count` returns `{"count": 5}` (with server running)

### TASK 3: CREATE frontend/src/lib/api.ts — Typed API client

- **IMPLEMENT**:
```ts
const API_BASE = import.meta.env.VITE_API_URL ?? ''

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, options)
  if (!res.ok) throw new Error(`API error ${res.status}: ${path}`)
  return res.json() as Promise<T>
}

export interface AlertItem {
  id: string
  severity: 'critical' | 'warning' | 'info'
  category: string
  title: string
  body: string
  action_label: string | null
  action_url: string | null
  is_resolved: boolean
  created_at: string
  resolved_at: string | null
}

export interface AlertCount {
  count: number
}

export const api = {
  getAlertCount: () => apiFetch<AlertCount>('/api/alerts/count'),
  getAlerts: (params?: { severity?: string; resolved?: boolean }) => {
    const qs = new URLSearchParams()
    if (params?.severity) qs.set('severity', params.severity)
    if (params?.resolved !== undefined) qs.set('resolved', String(params.resolved))
    return apiFetch<AlertItem[]>(`/api/alerts?${qs}`)
  },
  resolveAlert: (alertId: string) =>
    apiFetch(`/api/alerts/${alertId}/resolve`, { method: 'POST' }),
}
```
- **NOTE**: `API_BASE` is empty string in dev (Vite proxy handles `/api/*` → port 8000)
- **VALIDATE**: File compiles — `cd frontend && bun run build 2>&1 | grep -E "error|Error"` should return nothing

### TASK 4: CREATE frontend/src/components/layout/Sidebar.tsx — Persistent sidebar

- **IMPLEMENT**:
```tsx
import { useEffect, useState } from 'react'
import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard,
  ShieldCheck,
  Users,
  FileText,
  Bell,
  Settings,
  HelpCircle,
} from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { cn } from '@/lib/utils'
import { api } from '@/lib/api'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/compliance', label: 'Compliance', icon: ShieldCheck },
  { to: '/ratios', label: 'Staff Ratios', icon: Users },
  { to: '/reports', label: 'Parent Reports', icon: FileText },
  { to: '/alerts', label: 'Alerts', icon: Bell, showBadge: true },
]

export function Sidebar() {
  const [alertCount, setAlertCount] = useState(0)

  useEffect(() => {
    api.getAlertCount()
      .then(d => setAlertCount(d.count))
      .catch(() => {})

    // Refresh every 60 seconds
    const id = setInterval(() => {
      api.getAlertCount()
        .then(d => setAlertCount(d.count))
        .catch(() => {})
    }, 60_000)
    return () => clearInterval(id)
  }, [])

  return (
    <motion.aside
      initial={{ x: -20, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.2 }}
      className="w-64 h-screen bg-slate-900 border-r border-slate-800 flex flex-col fixed left-0 top-0 z-10"
    >
      {/* Logo / Center Name */}
      <div className="px-6 py-5">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center">
            <span className="text-white text-xs font-bold">CS</span>
          </div>
          <div>
            <p className="text-white font-semibold text-sm leading-tight">ChildcareOS</p>
            <p className="text-slate-500 text-xs">Sunshine Learning</p>
          </div>
        </div>
      </div>

      <Separator className="bg-slate-800" />

      {/* Main Nav */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map(({ to, label, icon: Icon, showBadge }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors',
                isActive
                  ? 'bg-slate-800 text-white'
                  : 'text-slate-400 hover:bg-slate-800 hover:text-slate-200'
              )
            }
          >
            <Icon size={18} />
            <span className="flex-1">{label}</span>
            {showBadge && alertCount > 0 && (
              <Badge
                variant="destructive"
                className="h-5 min-w-5 px-1 text-xs flex items-center justify-center"
              >
                {alertCount}
              </Badge>
            )}
          </NavLink>
        ))}
      </nav>

      <Separator className="bg-slate-800" />

      {/* Bottom links */}
      <div className="px-3 py-4 space-y-1">
        <button className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition-colors w-full">
          <Settings size={18} />
          Settings
        </button>
        <button className="flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-slate-400 hover:bg-slate-800 hover:text-slate-200 transition-colors w-full">
          <HelpCircle size={18} />
          Help
        </button>
      </div>
    </motion.aside>
  )
}
```
- **VALIDATE**: No TypeScript errors: `cd frontend && bun run build 2>&1 | grep -i error`

### TASK 5: CREATE frontend/src/components/layout/MainLayout.tsx — Layout wrapper

- **IMPLEMENT**:
```tsx
import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'

export function MainLayout() {
  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />
      {/* Main content — offset by sidebar width (w-64 = 256px) */}
      <main className="flex-1 ml-64 overflow-auto">
        <Outlet />
      </main>
    </div>
  )
}
```
- **VALIDATE**: File compiles without errors

### TASK 6: CREATE frontend/src/pages/Dashboard.tsx — Page stub

- **IMPLEMENT**:
```tsx
export default function Dashboard() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-white">Dashboard</h1>
      <p className="text-slate-400 mt-1">Command Center — coming soon</p>
    </div>
  )
}
```
- **VALIDATE**: File exists at correct path

### TASK 7: CREATE frontend/src/pages/Compliance.tsx — Page stub

- **IMPLEMENT**:
```tsx
export default function Compliance() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-white">Compliance</h1>
      <p className="text-slate-400 mt-1">Staff certifications & licensing — coming soon</p>
    </div>
  )
}
```

### TASK 8: CREATE frontend/src/pages/Ratios.tsx — Page stub

- **IMPLEMENT**:
```tsx
export default function Ratios() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-white">Staff Ratios</h1>
      <p className="text-slate-400 mt-1">Live ratio monitor — coming soon</p>
    </div>
  )
}
```

### TASK 9: CREATE frontend/src/pages/Reports.tsx — Page stub

- **IMPLEMENT**:
```tsx
export default function Reports() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-white">Parent Reports</h1>
      <p className="text-slate-400 mt-1">Daily report generator — coming soon</p>
    </div>
  )
}
```

### TASK 10: CREATE frontend/src/pages/Alerts.tsx — Page stub

- **IMPLEMENT**:
```tsx
export default function Alerts() {
  return (
    <div className="p-6">
      <h1 className="text-2xl font-semibold text-white">Alerts</h1>
      <p className="text-slate-400 mt-1">Proactive alerts feed — coming soon</p>
    </div>
  )
}
```

### TASK 11: UPDATE frontend/src/App.tsx — Wire routing and layout

- **IMPLEMENT**: Replace the entire file:
```tsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { MainLayout } from '@/components/layout/MainLayout'
import Dashboard from '@/pages/Dashboard'
import Compliance from '@/pages/Compliance'
import Ratios from '@/pages/Ratios'
import Reports from '@/pages/Reports'
import Alerts from '@/pages/Alerts'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/compliance" element={<Compliance />} />
          <Route path="/ratios" element={<Ratios />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/alerts" element={<Alerts />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```
- **GOTCHA**: Root `<Route>` wraps all child routes with `element={<MainLayout />}` — `<Outlet />` in MainLayout renders the matched child
- **GOTCHA**: `<Navigate to="/dashboard" replace />` handles the `/` → `/dashboard` redirect
- **VALIDATE**: `cd frontend && bun run build` — zero TypeScript errors

---

## TESTING STRATEGY

### Manual Validation

1. Open http://localhost:3010 — should redirect to `/dashboard`
2. Sidebar visible with all 5 nav items + icons
3. Alerts badge shows count (should be 5 with seeded data)
4. Click each nav item — active state highlights correctly
5. Page content area renders each page stub
6. Refresh on `/compliance` — stays on `/compliance` (not redirected)

### Edge Cases

- Backend down: alert count badge shows 0 (silent catch)
- Alert count updates after 60s interval without page reload
- Sidebar stays fixed while page content scrolls

---

## VALIDATION COMMANDS

### Level 1: Build

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/frontend && bun run build
# Expected: zero errors, "built in X.XXs"
```

### Level 2: Python import

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent && uv run python -c "from routers.alerts import router; print('alerts router OK')"
```

### Level 3: API endpoint

```bash
# With backend running (uv run uvicorn main:app --port 8000):
curl -s http://localhost:8000/api/alerts/count
# Expected: {"count":5}

curl -s "http://localhost:8000/api/alerts?resolved=false" | python3 -m json.tool | head -20
# Expected: JSON array of 5 alerts
```

### Level 4: Manual browser

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/frontend && bun dev
# Open http://localhost:3010
# - Should redirect to /dashboard
# - Sidebar visible with ChildcareOS logo
# - All 5 nav items with icons
# - Alerts badge shows "5"
# - Clicking nav items changes active state + page content
```

---

## ACCEPTANCE CRITERIA

- [ ] `bun run build` passes with zero TypeScript errors
- [ ] Navigating to `/` redirects to `/dashboard`
- [ ] All 5 routes render their respective page stubs
- [ ] Sidebar is fixed-position, 256px wide, slate-900 background
- [ ] Active nav item has `bg-slate-800 text-white` styling
- [ ] Alerts nav item shows red badge with unread count from API
- [ ] Badge count auto-refreshes every 60 seconds
- [ ] Backend not running: badge silently shows 0 (no error thrown)
- [ ] `GET /api/alerts/count` returns `{"count": N}`
- [ ] `GET /api/alerts` returns array of alert objects
- [ ] `POST /api/alerts/{id}/resolve` marks alert resolved

---

## COMPLETION CHECKLIST

- [ ] `agent/routers/alerts.py` created with count + list + resolve endpoints
- [ ] `agent/main.py` updated with `app.include_router(alerts.router, prefix="/api")`
- [ ] `frontend/src/lib/api.ts` created with typed `api` object
- [ ] `frontend/src/components/layout/Sidebar.tsx` created
- [ ] `frontend/src/components/layout/MainLayout.tsx` created
- [ ] `frontend/src/pages/Dashboard.tsx` created (stub)
- [ ] `frontend/src/pages/Compliance.tsx` created (stub)
- [ ] `frontend/src/pages/Ratios.tsx` created (stub)
- [ ] `frontend/src/pages/Reports.tsx` created (stub)
- [ ] `frontend/src/pages/Alerts.tsx` created (stub)
- [ ] `frontend/src/App.tsx` replaced with BrowserRouter + Routes
- [ ] Build passes, manual browser test passes

---

## NOTES

**React Router v7**: The package installed is `react-router-dom@7.13.1`. The API is identical to v6 for the patterns used here (`BrowserRouter`, `Routes`, `Route`, `NavLink`, `Outlet`, `Navigate`). No v7-specific breaking changes affect this feature.

**Sidebar width**: Fixed at `w-64` (256px). Content area uses `ml-64` to offset. This is intentionally not collapsible in MVP — mobile is out of scope.

**Badge variant**: Shadcn's `Badge` with `variant="destructive"` gives the red alert badge. Check `frontend/src/components/ui/badge.tsx` for available variants before implementing.

**Alert count join**: The query uses `center_id = (SELECT id FROM centers LIMIT 1)` — acceptable for single-center MVP. Will need updating for multi-tenant.

**Confidence Score: 9/10** — minimal complexity, all dependencies installed, patterns are clear.
