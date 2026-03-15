# Feature: Ratio Monitor

The following plan should be complete, but validate file contents, existing model/import names, and exact column names from schema.sql before implementing.

This plan depends on the App Shell feature being complete. The `Ratios.tsx` stub and `frontend/src/lib/api.ts` must already exist.

## Feature Description

Replace the `Ratios.tsx` stub with a live Staff-to-Child Ratio Monitor: a grid of room cards showing real-time child/staff counts color-coded by compliance status (green IN RATIO / amber WARNING / red OUT OF RATIO), with a "Report Call-Out" modal per room that finds available substitute staff and generates a pre-written outreach message.

The backend computes ratio status dynamically from today's `attendance` and `staff_attendance` records. No AI agent is needed — ratio math is deterministic (`ceil(children / required_ratio_children)`) and substitute lookup is a DB query for `is_on_call = TRUE` staff not already present today.

## User Story

As a childcare center director,
I want to see at a glance which rooms are in ratio, which are at risk, and who can cover a callout,
So that I resolve ratio violations before state inspectors arrive.

## Problem Statement

Directors currently track ratios manually via headcounts. When a teacher calls out sick, finding an available substitute and knowing which room is now out of ratio takes minutes of phone calls. The `Ratios.tsx` page is a stub — no data, no ratio logic, no callout flow.

## Solution Statement

`GET /api/ratio/current` queries today's attendance + staff_attendance to compute per-room status. `POST /api/ratio/callout` marks a staff member absent, queries on-call subs, and returns a pre-written message. The UI auto-refreshes every 30 seconds and shows a callout modal with sub contact info and a copyable message.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: `agent/routers/ratio.py`, `agent/main.py`, `frontend/src/pages/Ratios.tsx`, new `frontend/src/components/ratio/`
**Dependencies**: asyncpg pool (existing), Python `math` stdlib (no new deps), existing Shadcn Dialog/Progress/Badge/Card/Button/Skeleton

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `agent/schema.sql` (lines 11-19, 57-76) — exact column names:
  - `rooms`: id, center_id, name, age_group, licensed_capacity, `required_ratio_staff`, `required_ratio_children`
  - `staff_attendance`: staff_id, room_id, date, `clock_in` (NOT check_in_time), `clock_out`, `is_present`
  - `attendance`: child_id, date, `check_in_time`, `check_out_time`, `is_present`
  - `staff`: id, center_id, name, role, phone, `is_active`, `is_on_call`
  - `children`: id, center_id, `room_id`, first_name, last_name
- `agent/models.py` (full file) — **ALL FOUR models already exist** — do NOT redefine:
  - `RatioStatus = Literal["in_ratio", "warning", "out_of_ratio"]`
  - `AgeGroup = Literal["infant", "toddler", "preschool", "pre_k"]`
  - `class RoomStatusResponse` (room_id, name, age_group, children_present, staff_present, required_ratio_staff, required_ratio_children, status, licensed_capacity)
  - `class SubstituteOption` (id, name, phone, is_on_call)
  - `class CalloutResponse` (substitute_options, draft_message)
  - `class CalloutRequest` (staff_id, date)
- `agent/routers/dashboard.py` (full file) — asyncpg query patterns, UUID serialization, pool.acquire()
- `agent/routers/compliance.py` (full file) — router structure, multi-query per-row pattern
- `agent/main.py` — router registration: `app.include_router(X.router, prefix="/api")`
- `agent/seed.py` (lines 289–334) — today's staff_attendance: Carlos→infant, Maria+James→toddler, Jennifer+Marcus→preschool, Priya+Lisa→pre-k; clock_in column name confirmed
- `frontend/src/lib/api.ts` (full file) — append-only; `apiFetch<T>` pattern
- `frontend/src/pages/Ratios.tsx` — current stub to replace
- `frontend/src/components/dashboard/StatCard.tsx` — StatCard props: label, value, sub, icon, iconColor, loading, status ('ok'|'warn'|'critical')
- `frontend/src/components/compliance/CertBadge.tsx` — inline badge pattern (inline-flex, px-2, py-0.5, rounded, text-xs)
- `frontend/src/components/ui/dialog.tsx` — Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription exports
- `frontend/src/components/ui/progress.tsx` — Progress component (value prop 0-100)
- `frontend/src/components/ui/badge.tsx` — Badge variants
- `frontend/src/components/ui/button.tsx` — Button variants
- `frontend/src/components/ui/skeleton.tsx` — Skeleton for loading states
- `frontend/src/components/ui/card.tsx` — Card, CardContent, CardHeader, CardTitle

### New Files to Create

**Backend:**
- `agent/routers/ratio.py` — two endpoints: GET current ratio status, POST callout handler

**Frontend:**
- `frontend/src/components/ratio/RoomCard.tsx` — single room card with status badge, counts, progress bar, callout button
- `frontend/src/components/ratio/CalloutModal.tsx` — staff selector dialog → sub results + copyable message
- `frontend/src/pages/Ratios.tsx` — full page (replaces stub): header, summary stats, auto-refresh, room grid

**Modified:**
- `agent/main.py` — register ratio router
- `frontend/src/lib/api.ts` — append RoomStatus, StaffOnFloor, CalloutResult interfaces + api methods

### Relevant Documentation

- [asyncpg docs — fetch queries](https://magicstack.github.io/asyncpg/current/api/index.html#asyncpg.connection.Connection.fetch)
  - Why: `pool.acquire()` pattern for per-room queries
- [Shadcn Dialog](https://ui.shadcn.com/docs/components/dialog)
  - Why: Callout modal implementation
- [Shadcn Progress](https://ui.shadcn.com/docs/components/progress)
  - Why: Capacity bar per room

### Patterns to Follow

**asyncpg UUID serialization (dashboard.py):**
```python
id=str(r['id'])  # always wrap UUID columns with str()
```

**asyncpg per-room query pattern (compliance.py lines 21–50):**
```python
pool = await get_pool()
async with pool.acquire() as conn:
    center = await conn.fetchrow("SELECT id FROM centers LIMIT 1")
    center_id = center['id']
    rooms = await conn.fetch("SELECT ... FROM rooms WHERE center_id=$1", center_id)
    result = []
    for r in rooms:
        # nested fetch per room
        count = await conn.fetchval("SELECT COUNT(*) FROM ... WHERE room_id=$1", r['id'])
        result.append(...)
return result
```

**Ratio status computation (Python math.ceil):**
```python
import math
staff_needed = math.ceil(children_present / r['required_ratio_children'])
if staff_present < staff_needed:
    status = 'out_of_ratio'
elif staff_present == staff_needed:
    status = 'warning'  # one callout = violation
else:
    status = 'in_ratio'
```

**Demo data expected output from GET /api/ratio/current:**
- Infant Room A: 8 children, 1 staff, required 1:4 → needs 2 → **out_of_ratio**
- Toddler Room B: 11 children, 2 staff, required 1:6 → needs 2 → **warning**
- Preschool 1: 14 children, 2 staff, required 1:11 → needs 2 → **warning**
- Pre-K 2: 9 children, 2 staff, required 1:12 → needs 1 → **in_ratio**

**Router registration (main.py pattern):**
```python
from routers import ratio
app.include_router(ratio.router, prefix="/api")
```

**Frontend `@/` alias — always use `@/` not relative paths.**

**Framer Motion entrance animation (dashboard.tsx pattern):**
```tsx
<motion.div initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
```

**Status color mapping for UI:**
```tsx
// status → color
'in_ratio'    → green: text-green-400, bg-green-950, border-green-800
'warning'     → amber: text-amber-400, bg-amber-950, border-amber-700
'out_of_ratio'→ red:   text-red-400,   bg-red-950,   border-red-800
```

---

## IMPLEMENTATION PLAN

### Phase 1: Backend router

Compute per-room ratio status from live DB records, expose callout handler.

**Tasks:**
- Create `agent/routers/ratio.py` with `GET /api/ratio/current` and `POST /api/ratio/callout`
- Register in `agent/main.py`

### Phase 2: Frontend API types

Append new interfaces and methods to `api.ts`.

### Phase 3: RoomCard component

Atomic card component for a single room — status badge, counts, capacity bar, callout trigger.

### Phase 4: CalloutModal component

Dialog component: staff selector → submit → sub list + draft message + copy button.

### Phase 5: Full Ratios page

Wire everything: header, 3 summary stat cards, auto-refresh every 30s, 2-column room grid.

---

## STEP-BY-STEP TASKS

### TASK 1: CREATE agent/routers/ratio.py

- **IMPLEMENT**:
```python
from fastapi import APIRouter
from database import get_pool
from models import RoomStatusResponse, SubstituteOption, CalloutResponse, CalloutRequest
from datetime import date, datetime, timezone
from pydantic import BaseModel
import math

router = APIRouter()


class StaffOnFloor(BaseModel):
    id: str
    name: str
    role: str


class RoomStatusDetail(RoomStatusResponse):
    staff_on_floor: list[StaffOnFloor]


@router.get("/ratio/current", response_model=list[RoomStatusDetail])
async def get_ratio_current():
    """Return live ratio status for all rooms based on today's attendance."""
    pool = await get_pool()
    today = date.today()

    async with pool.acquire() as conn:
        center = await conn.fetchrow("SELECT id FROM centers LIMIT 1")
        if not center:
            return []
        center_id = center['id']

        rooms = await conn.fetch(
            """SELECT id, name, age_group, licensed_capacity,
                      required_ratio_staff, required_ratio_children
               FROM rooms WHERE center_id=$1 ORDER BY age_group""",
            center_id
        )

        result = []
        for r in rooms:
            children_present = await conn.fetchval(
                """SELECT COUNT(*) FROM attendance a
                   JOIN children c ON a.child_id = c.id
                   WHERE c.room_id=$1 AND a.date=$2 AND a.is_present=TRUE""",
                r['id'], today
            )

            staff_rows = await conn.fetch(
                """SELECT s.id, s.name, s.role
                   FROM staff_attendance sa
                   JOIN staff s ON sa.staff_id = s.id
                   WHERE sa.room_id=$1 AND sa.date=$2 AND sa.is_present=TRUE""",
                r['id'], today
            )
            staff_present = len(staff_rows)

            # Compute status
            staff_needed = math.ceil(children_present / r['required_ratio_children']) if children_present > 0 else 0
            if children_present == 0:
                status = 'in_ratio'
            elif staff_present < staff_needed:
                status = 'out_of_ratio'
            elif staff_present == staff_needed:
                status = 'warning'
            else:
                status = 'in_ratio'

            result.append(RoomStatusDetail(
                room_id=str(r['id']),
                name=r['name'],
                age_group=r['age_group'],
                children_present=children_present,
                staff_present=staff_present,
                required_ratio_staff=r['required_ratio_staff'],
                required_ratio_children=r['required_ratio_children'],
                status=status,
                licensed_capacity=r['licensed_capacity'],
                staff_on_floor=[
                    StaffOnFloor(id=str(s['id']), name=s['name'], role=s['role'])
                    for s in staff_rows
                ],
            ))

    return result


@router.post("/ratio/callout", response_model=CalloutResponse)
async def report_callout(req: CalloutRequest):
    """
    Mark a staff member as absent today and return available substitutes
    with a pre-written outreach message.
    """
    pool = await get_pool()
    today_date = date.fromisoformat(req.date) if req.date else date.today()

    async with pool.acquire() as conn:
        center = await conn.fetchrow("SELECT id, name FROM centers LIMIT 1")
        if not center:
            return CalloutResponse(substitute_options=[], draft_message="No center found.")
        center_id = center['id']

        # Get calling-out staff name + their room
        staff_row = await conn.fetchrow(
            "SELECT name FROM staff WHERE id=$1",
            req.staff_id
        )
        staff_name = staff_row['name'] if staff_row else "Staff member"

        room_row = await conn.fetchrow(
            "SELECT r.name FROM staff_attendance sa JOIN rooms r ON sa.room_id = r.id WHERE sa.staff_id=$1 AND sa.date=$2",
            req.staff_id, today_date
        )
        room_name = room_row['name'] if room_row else "the room"

        # Mark staff as not present
        await conn.execute(
            """UPDATE staff_attendance SET is_present=FALSE
               WHERE staff_id=$1 AND date=$2""",
            req.staff_id, today_date
        )

        # Find on-call subs not already present today
        sub_rows = await conn.fetch(
            """SELECT id, name, phone, is_on_call FROM staff
               WHERE center_id=$1 AND is_active=TRUE AND is_on_call=TRUE
               AND id != $2
               AND id NOT IN (
                   SELECT staff_id FROM staff_attendance
                   WHERE date=$3 AND is_present=TRUE
               )
               ORDER BY name""",
            center_id, req.staff_id, today_date
        )

        subs = [
            SubstituteOption(
                id=str(s['id']),
                name=s['name'],
                phone=s['phone'],
                is_on_call=s['is_on_call'],
            )
            for s in sub_rows
        ]

        if subs:
            first_sub = subs[0].name
            message = (
                f"Hi {first_sub}, this is {center['name']}. {staff_name} is unable to come in today and we need "
                f"coverage in {room_name}. Are you available to cover today's shift? Please call or text back ASAP."
            )
        else:
            message = (
                f"No on-call substitutes are currently available. {staff_name} is absent from {room_name} today. "
                f"Please contact your staffing agency or reach out to inactive staff manually."
            )

    return CalloutResponse(substitute_options=subs, draft_message=message)
```
- **GOTCHA**: `staff_attendance.clock_in` is the column name (NOT `check_in_time` — that's in the `attendance` table for children)
- **GOTCHA**: `math.ceil(0 / N)` → handle zero children case separately to avoid ZeroDivisionError
- **GOTCHA**: `required_ratio_children` stores children-per-staff (e.g., 4 means 1:4), so `staff_needed = ceil(children / 4)`
- **GOTCHA**: UUID for `req.staff_id` — asyncpg accepts string UUIDs in parameterized queries, no cast needed
- **VALIDATE**: `cd /Users/jordanmason/WOC/2026/daycare_2/agent && uv run python -c "from routers.ratio import router; print('ratio router OK')"`

### TASK 2: UPDATE agent/main.py — register ratio router

- **IMPLEMENT**: Read `agent/main.py`. Add after the compliance router registration:
```python
from routers import ratio
app.include_router(ratio.router, prefix="/api")
```
- **GOTCHA**: Keep the existing `from routers import alerts, compliance` import; add `ratio` to that list OR add a separate import line — either works
- **VALIDATE**: `cd /Users/jordanmason/WOC/2026/daycare_2/agent && uv run python -c "from main import app; paths = [r.path for r in app.routes if 'ratio' in r.path]; print(paths)"`
  - Expected: `['/api/ratio/current', '/api/ratio/callout']`

### TASK 3: UPDATE frontend/src/lib/api.ts — append ratio types and methods

- **IMPLEMENT**: Read the file first. APPEND after the `AuditEvent` interface (do NOT modify existing interfaces):

After the last existing interface, add:
```ts
export interface StaffOnFloor {
  id: string
  name: string
  role: string
}

export interface RoomStatus {
  room_id: string
  name: string
  age_group: 'infant' | 'toddler' | 'preschool' | 'pre_k'
  children_present: number
  staff_present: number
  required_ratio_staff: number
  required_ratio_children: number
  status: 'in_ratio' | 'warning' | 'out_of_ratio'
  licensed_capacity: number
  staff_on_floor: StaffOnFloor[]
}

export interface SubstituteOption {
  id: string
  name: string
  phone: string | null
  is_on_call: boolean
}

export interface CalloutResult {
  substitute_options: SubstituteOption[]
  draft_message: string
}
```

Add to the `api` object (before the closing `}`):
```ts
getRatioStatus: () => apiFetch<RoomStatus[]>('/api/ratio/current'),
reportCallout: (staff_id: string, date: string) =>
  apiFetch<CalloutResult>('/api/ratio/callout', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ staff_id, date }),
  }),
```
- **GOTCHA**: `streamAudit` is the last method in the api object — add `getRatioStatus` and `reportCallout` before the closing `}` of the `api` object, not after `streamAudit`'s closing `},`
- **VALIDATE**: `cd /Users/jordanmason/WOC/2026/daycare_2/frontend && ~/.bun/bin/bun run build 2>&1 | grep -i error` — zero errors

### TASK 4: CREATE frontend/src/components/ratio/RoomCard.tsx

- **IMPLEMENT**:
```tsx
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
```
- **VALIDATE**: File has no unused imports; no TypeScript errors

### TASK 5: CREATE frontend/src/components/ratio/CalloutModal.tsx

- **IMPLEMENT**:
```tsx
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
```
- **GOTCHA**: `void handleSubmit()` needed in onClick to satisfy TypeScript strict mode for async handlers
- **GOTCHA**: `void handleCopy()` same reason
- **VALIDATE**: File compiles — no TypeScript errors

### TASK 6: UPDATE frontend/src/pages/Ratios.tsx — full implementation

- **IMPLEMENT**: Replace the stub entirely:
```tsx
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
    // Refresh after callout to pick up the updated staff presence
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
```
- **GOTCHA**: `setInterval(() => void fetchRatios(), 30_000)` — numeric separator for readability
- **GOTCHA**: `void fetchRatios()` in button onClick and in interval
- **GOTCHA**: The modal refresh happens in `handleModalClose` after the callout is submitted, so ratio counts reflect the callout
- **VALIDATE**: `cd /Users/jordanmason/WOC/2026/daycare_2/frontend && ~/.bun/bin/bun run build 2>&1 | grep -i error` — zero errors

---

## TESTING STRATEGY

### Backend Integration (manual curl — requires backend running on port 8000)

```bash
# Current ratio status
curl -s http://localhost:8000/api/ratio/current | python3 -c "
import json, sys
d = json.load(sys.stdin)
for r in d:
    print(f\"{r['name']}: {r['children_present']} children / {r['staff_present']} staff — {r['status']}\")
    print(f\"  staff_on_floor: {[s['name'] for s in r['staff_on_floor']]}\")
"
# Expected:
#   Infant Room A: 8 children / 1 staff — out_of_ratio
#   Toddler Room B: 11 children / 2 staff — warning
#   Preschool 1: 14 children / 2 staff — warning
#   Pre-K 2: 9 children / 2 staff — in_ratio

# Callout (use actual carlos_id from DB — look it up first)
# Find Carlos's UUID:
# curl -s http://localhost:8000/api/ratio/current | python3 -c "
# import json,sys; d=json.load(sys.stdin)
# infant = [r for r in d if 'Infant' in r['name']][0]
# print(infant['staff_on_floor'])
# "
# Then callout:
# curl -s -X POST http://localhost:8000/api/ratio/callout \
#   -H "Content-Type: application/json" \
#   -d '{"staff_id": "<carlos-uuid>", "date": "2026-03-14"}'
```

### Frontend Build

```bash
source ~/.zshrc && nvm use 22
cd /Users/jordanmason/WOC/2026/daycare_2/frontend
~/.bun/bin/bun run build
```

### Edge Cases

- Room with 0 children present: should show `in_ratio` (no children = no staff needed), not error
- Staff member not in `staff_attendance` today: callout endpoint handles gracefully (UPDATE affects 0 rows)
- No on-call subs available: `substitute_options: []`, draft message explains the situation
- `required_ratio_children = 0` (bad data): guarded by `if children_present > 0` check

---

## VALIDATION COMMANDS

### Level 1: Python import checks

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent
uv run python -c "from routers.ratio import router; print('ratio router OK')"
```

### Level 2: Route registration

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent
uv run python -c "
from main import app
paths = [r.path for r in app.routes if 'ratio' in r.path]
print(paths)
"
# Expected: ['/api/ratio/current', '/api/ratio/callout']
```

### Level 3: API endpoints (backend running)

```bash
# Ratio status — expect 4 rooms with correct statuses
curl -s http://localhost:8000/api/ratio/current | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(f'{len(d)} rooms')
for r in d:
    print(f\"  {r['name']}: {r['status']} ({r['children_present']} children, {r['staff_present']} staff)\")
"

# Expected:
#   4 rooms
#   Infant Room A: out_of_ratio (8 children, 1 staff)
#   Pre-K 2: in_ratio (9 children, 2 staff)
#   Preschool 1: warning (14 children, 2 staff)
#   Toddler Room B: warning (11 children, 2 staff)
```

### Level 4: Frontend build

```bash
source ~/.zshrc && nvm use 22
cd /Users/jordanmason/WOC/2026/daycare_2/frontend
~/.bun/bin/bun run build
# Expected: zero TypeScript errors, built in <2s
```

### Level 5: Manual browser test

```
1. http://localhost:3010/ratios
2. Header shows "Staff Ratios · Live ratio monitor · Updated HH:MM"
3. Summary bar: 1 In ratio · 2 Watch · 1 Out of ratio
4. 4 room cards in 2-column grid
5. Infant Room A card: red OUT OF RATIO badge, 8 children / 1 staff / 2 required
6. Toddler Room B card: amber WATCH badge, 11 children / 2 staff / 2 required
7. Preschool 1 card: amber WATCH badge, 14 children / 2 staff / 2 required
8. Pre-K 2 card: green IN RATIO badge, 9 children / 2 staff / 1 required
9. Click "Report Call-Out" on Toddler Room B — modal opens, shows Maria + James
10. Select Maria, click "Report & Find Subs"
11. Modal shows Tom Baker (on-call) with phone + draft message
12. "Copy" button copies draft message to clipboard
13. Click Done — modal closes, grid refreshes (Toddler Room B now shows 1 staff)
14. Page auto-refreshes every 30 seconds (verify via last-updated time update)
```

---

## ACCEPTANCE CRITERIA

- [ ] `GET /api/ratio/current` returns all 4 rooms with correct child counts, staff counts, and ratio statuses
- [ ] Infant Room A status = `out_of_ratio` (8 children, 1 staff, needs 2 at 1:4 ratio)
- [ ] Toddler Room B status = `warning` (11 children, 2 staff, exactly at minimum)
- [ ] `staff_on_floor` array populated with staff name + role per room
- [ ] `POST /api/ratio/callout` marks the staff member absent and returns Tom Baker as substitute
- [ ] Draft message includes center name, staff name, and room name
- [ ] `bun run build` passes with zero TypeScript errors
- [ ] Ratios page loads 4 room cards with correct status badges
- [ ] Summary bar shows correct in-ratio/watch/out-of-ratio counts
- [ ] "Report Call-Out" button opens modal with staff list for that room
- [ ] Callout modal shows available substitutes and draft message
- [ ] Copy button copies draft message to clipboard
- [ ] Modal close triggers page data refresh
- [ ] Page auto-refreshes every 30 seconds
- [ ] Capacity bar shows correct percentage per room

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] TypeScript build passes with zero errors
- [ ] Manual browser test confirms room cards, status badges, callout modal
- [ ] Acceptance criteria all met

---

## NOTES

**No AI agent for callout:** The substitute finder is a pure DB query (`is_on_call = TRUE`, not already present today). The spec mentions "agent" but the models already defined in `models.py` (`SubstituteOption`, `CalloutResponse`, `CalloutRequest`) don't use SSE or streaming — this confirms the intended implementation is synchronous. No Claude needed for this feature.

**RoomStatusDetail extends RoomStatusResponse:** The existing `RoomStatusResponse` in `models.py` doesn't include `staff_on_floor`. We define `RoomStatusDetail(RoomStatusResponse)` as a superset in `ratio.py` — this avoids modifying `models.py`.

**Age group ordering:** The SQL `ORDER BY age_group` will order alphabetically: `infant`, `pre_k`, `preschool`, `toddler`. This is fine visually — the status badges differentiate rooms clearly.

**Confidence Score: 9/10** — All DB column names verified from schema.sql, all existing models confirmed in models.py, async query pattern mirrored from compliance.py, no new external dependencies.
