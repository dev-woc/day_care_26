# Feature: Compliance Agent & UI

The following plan should be complete, but validate file contents, existing model/import names, and exact column names from schema.sql before implementing.

This plan depends on the App Shell feature being complete (`app-shell-sidebar-routing.md`). The `Compliance.tsx` stub and `frontend/src/lib/api.ts` must already exist.

## Feature Description

Replace the `Compliance.tsx` stub with the full Compliance & Licensing module: a staff certification tracker table (staff rows × cert type columns, each cell color-coded green/amber/red), a "Run Audit" button that streams a live Claude-powered compliance audit via SSE, and an "Export Report" button that downloads a pre-inspection readiness report. The backend adds a `ComplianceAgent` that calls Claude Sonnet 4.6 with the staff cert data, parses the JSON response into `Alert` records, and streams progress back to the UI. Filters allow toggling between All Staff and Issues Only.

## User Story

As a childcare center director,
I want to see every staff member's certification status in a color-coded table and run a one-click AI audit that finds issues before state inspectors do,
So that I never discover an expired certification during an inspection.

## Problem Statement

Directors track certifications in spreadsheets. Expirations are discovered late. The `Compliance.tsx` page is a stub — no cert data, no audit capability, no export.

## Solution Statement

Create three backend endpoints (`GET /api/compliance/staff`, `POST /api/compliance/audit/run` SSE stream, `GET /api/compliance/report`) backed by a `ComplianceAgent` that loads DB data, calls Claude, and persists alerts. Build the UI as a full-page table with cert badges, a streaming audit runner with live progress, and a downloadable inspection report.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: High
**Primary Systems Affected**: `agent/agents/compliance_agent.py`, `agent/routers/compliance.py`, `agent/main.py`, `frontend/src/pages/Compliance.tsx`, new `frontend/src/components/compliance/`
**Dependencies**: Anthropic SDK (installed in uv), `asyncpg` pool (existing), `StaffWithCerts` + `CertificationResponse` models (existing in `agent/models.py`), all Shadcn components (installed)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `agent/models.py` (full file) — `StaffWithCerts`, `CertificationResponse`, `AlertResponse`, `CertType`, `CertStatus` exact field names; do NOT redefine
- `agent/routers/dashboard.py` (full file) — asyncpg query pattern, `get_pool()` usage, Pydantic response_model, `str(r['id'])` UUID serialization
- `agent/routers/alerts.py` (full file) — router structure to mirror exactly
- `agent/database.py` (full file) — `get_pool()` import
- `agent/schema.sql` — exact column names: `certifications.cert_type`, `certifications.expiry_date`, `certifications.status`, `certifications.issued_date`, `staff.name`, `staff.role`, `staff.is_active`, `staff.is_on_call`
- `agent/main.py` — router registration pattern (`app.include_router(X.router, prefix="/api")`)
- `agent/seed.py` (lines 1–80) — staff + cert data shape, demo scenarios (Maria CPR 23d, James cont_ed expired, Lisa state_license 45d)
- `frontend/src/lib/api.ts` (full file) — existing interfaces and `apiFetch` pattern to mirror; append-only
- `frontend/src/pages/Compliance.tsx` — current stub to replace
- `frontend/src/components/dashboard/TopAlerts.tsx` — severity color mapping pattern to reuse
- `frontend/src/components/dashboard/StatCard.tsx` — Card + Skeleton loading pattern
- `frontend/src/components/ui/table.tsx` — Table, TableHeader, TableRow, TableHead, TableBody, TableCell exports
- `frontend/src/components/ui/badge.tsx` — Badge variants
- `frontend/src/components/ui/button.tsx` — Button variants
- `frontend/src/components/ui/skeleton.tsx` — Skeleton for loading states
- `frontend/src/components/ui/tabs.tsx` — Tabs, TabsList, TabsTrigger, TabsContent for All/Issues filter
- `app_spec.txt` lines 403–440 — exact `COMPLIANCE_AUDIT_PROMPT` text to use verbatim

### New Files to Create

**Backend:**
- `agent/agents/compliance_agent.py` — ComplianceAgent class: loads DB data, calls Claude, saves alerts
- `agent/routers/compliance.py` — three endpoints: staff list, audit SSE run, inspection report

**Frontend:**
- `frontend/src/components/compliance/CertBadge.tsx` — single cert status cell (green/amber/red)
- `frontend/src/components/compliance/CertTracker.tsx` — staff × cert table with filter tabs
- `frontend/src/pages/Compliance.tsx` — full page implementation (replaces stub)

**Modified:**
- `agent/main.py` — register compliance router
- `frontend/src/lib/api.ts` — append compliance types and methods

### Relevant Documentation

- [FastAPI StreamingResponse](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse) — SSE pattern for POST endpoints
- [Anthropic SDK Python — Messages](https://docs.anthropic.com/en/api/messages) — `client.messages.create(model="claude-sonnet-4-6", max_tokens=2048, messages=[...])`
- [asyncio generator with asyncpg](https://magicstack.github.io/asyncpg/current/) — pool.acquire() inside async generator
- [SSE format](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events#event_stream_format) — `data: {...}\n\n` format
- [fetch ReadableStream for POST SSE](https://developer.mozilla.org/en-US/docs/Web/API/ReadableStream) — frontend pattern for consuming SSE from POST

### Patterns to Follow

**asyncpg UUID serialization (from dashboard.py):**
```python
id=str(r['id'])  # always wrap UUID columns with str()
```

**asyncpg query pattern (from dashboard.py):**
```python
pool = await get_pool()
async with pool.acquire() as conn:
    rows = await conn.fetch("SELECT ... FROM staff WHERE center_id=$1", center_id)
    row = await conn.fetchrow("SELECT ...")
    val = await conn.fetchval("SELECT COUNT(*) ...")
```

**FastAPI SSE streaming pattern:**
```python
from fastapi.responses import StreamingResponse
import json

async def event_stream():
    yield f"data: {json.dumps({'event': 'start'})}\n\n"
    # ... do work ...
    yield f"data: {json.dumps({'event': 'complete', 'count': n})}\n\n"

@router.post("/compliance/audit/run")
async def run_audit():
    return StreamingResponse(event_stream(), media_type="text/event-stream")
```

**Anthropic SDK pattern:**
```python
import anthropic
import os

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=2048,
    messages=[{"role": "user", "content": prompt}]
)
text = response.content[0].text
```

**Frontend SSE from POST (fetch + ReadableStream):**
```ts
async function* streamAudit(): AsyncGenerator<AuditEvent> {
  const res = await fetch('/api/compliance/audit/run', { method: 'POST' })
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n\n')
    buffer = lines.pop() ?? ''
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        yield JSON.parse(line.slice(6)) as AuditEvent
      }
    }
  }
}
```

**Cert days calculation:**
```python
from datetime import date
days_until_expiry = (expiry_date - date.today()).days
# Compute status dynamically (don't trust stored status — it may be stale)
if days_until_expiry < 0:
    status = 'expired'
elif days_until_expiry <= 60:
    status = 'expiring_soon'
else:
    status = 'current'
```

**CertBadge color logic:**
```tsx
// current → green dot "OK"
// expiring_soon (>30d) → amber "45d"
// expiring_soon (≤30d) → amber "⚠ 23d"
// expired → red "EXPIRED"
// missing (no cert record) → slate "—"
```

**Router registration (from main.py pattern):**
```python
from routers import compliance
app.include_router(compliance.router, prefix="/api")
```

**Deduplication for audit alerts:**
```python
# Only insert if no unresolved alert with same staff name + cert type + severity exists today
existing = await conn.fetchval("""
    SELECT id FROM alerts
    WHERE center_id=$1 AND is_resolved=FALSE
      AND title LIKE $2 AND severity=$3
""", center_id, f"%{staff_name}%", severity)
if not existing:
    await conn.execute("INSERT INTO alerts ...")
```

**Import alias — always `@/` not relative paths.**

---

## IMPLEMENTATION PLAN

### Phase 1: ComplianceAgent (Python)

Build the Claude-powered audit agent that loads cert data, calls Claude, parses JSON, and saves alerts.

### Phase 2: Compliance Router (Python)

Create three endpoints: staff list, SSE audit run, text report. Register in main.py.

### Phase 3: Frontend API Client (TypeScript)

Append compliance types and methods to api.ts.

### Phase 4: CertBadge Component

Small, atomic component for a single cert cell.

### Phase 5: CertTracker Table Component

Full staff × cert table with filter tabs.

### Phase 6: Compliance Page

Wire everything together: header with action buttons, table, streaming audit progress UI.

---

## STEP-BY-STEP TASKS

### TASK 1: CREATE agent/agents/compliance_agent.py — Claude-powered audit agent

- **IMPLEMENT**:
```python
import anthropic
import json
import os
from datetime import date
from database import get_pool

COMPLIANCE_AUDIT_PROMPT = """
You are a childcare compliance specialist reviewing staff certification records for {center_name} in {state}.

Current date: {today}

Staff certification data:
{staff_certs_json}

State requirements for {state}:
- CPR/First Aid: must be current, valid for 2 years
- Background check: must be renewed every 5 years
- State teaching license: must be renewed per state schedule
- Continuing education: 10 hours per year minimum

Review each staff member's certifications and:
1. Identify any expired certifications (CRITICAL)
2. Identify any certifications expiring within 30 days (WARNING)
3. Identify any certifications expiring within 60 days (INFO)
4. Note any missing certifications for required roles

Return a JSON list of alerts in this format:
[
  {{
    "severity": "critical" | "warning" | "info",
    "staff_name": "...",
    "cert_type": "...",
    "issue": "...",
    "days_until_expiry": 23,
    "action_label": "Send Reminder",
    "recommended_message": "..."
  }}
]

Return ONLY the JSON array. No preamble, no markdown, no explanation.
"""


async def run_compliance_audit():
    """
    Load staff + cert data, call Claude, parse alerts, save to DB.
    Yields progress dicts for SSE streaming.
    """
    pool = await get_pool()

    async with pool.acquire() as conn:
        center = await conn.fetchrow(
            "SELECT id, name, state FROM centers LIMIT 1"
        )
        if not center:
            yield {"event": "error", "message": "No center found"}
            return

        center_id = center['id']
        center_name = center['name']
        state = center['state']

        # Load all active staff with their certifications
        staff_rows = await conn.fetch(
            """SELECT s.id, s.name, s.role
               FROM staff s
               WHERE s.center_id = $1 AND s.is_active = TRUE
               ORDER BY s.name""",
            center_id
        )

        staff_certs = []
        for staff in staff_rows:
            certs = await conn.fetch(
                """SELECT cert_type, issued_date, expiry_date
                   FROM certifications WHERE staff_id = $1""",
                staff['id']
            )
            staff_certs.append({
                "name": staff['name'],
                "role": staff['role'],
                "certifications": [
                    {
                        "cert_type": c['cert_type'],
                        "issued_date": c['issued_date'].isoformat() if c['issued_date'] else None,
                        "expiry_date": c['expiry_date'].isoformat(),
                        "days_until_expiry": (c['expiry_date'] - date.today()).days,
                    }
                    for c in certs
                ]
            })

    yield {"event": "loaded", "staff_count": len(staff_certs)}

    # Build prompt and call Claude
    prompt = COMPLIANCE_AUDIT_PROMPT.format(
        center_name=center_name,
        state=state,
        today=date.today().isoformat(),
        staff_certs_json=json.dumps(staff_certs, indent=2),
    )

    yield {"event": "calling_claude", "message": "Analyzing certification records..."}

    try:
        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = response.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        alert_list = json.loads(raw)
    except Exception as e:
        yield {"event": "error", "message": f"Claude error: {str(e)}"}
        return

    yield {"event": "parsed", "alerts_found": len(alert_list)}

    # Save alerts to DB (deduplicate)
    saved_count = 0
    async with pool.acquire() as conn:
        for alert in alert_list:
            staff_name = alert.get("staff_name", "")
            severity = alert.get("severity", "info")
            cert_type = alert.get("cert_type", "")
            issue = alert.get("issue", "")
            days = alert.get("days_until_expiry", 0)
            action_label = alert.get("action_label", "View Details")

            title = f"{cert_type.replace('_', ' ').title()} — {staff_name}"
            body = issue

            # Deduplicate: skip if unresolved alert with same title+severity exists
            existing = await conn.fetchval(
                """SELECT id FROM alerts
                   WHERE center_id=$1 AND is_resolved=FALSE
                     AND title=$2 AND severity=$3""",
                center_id, title, severity
            )
            if existing:
                continue

            await conn.execute(
                """INSERT INTO alerts
                   (center_id, severity, category, title, body, action_label)
                   VALUES ($1, $2, 'compliance', $3, $4, $5)""",
                center_id, severity, title, body, action_label
            )
            saved_count += 1

            yield {
                "event": "alert_saved",
                "severity": severity,
                "staff_name": staff_name,
                "cert_type": cert_type,
                "days_until_expiry": days,
                "title": title,
            }

    yield {"event": "complete", "alerts_generated": saved_count}
```
- **GOTCHA**: The async generator `run_compliance_audit()` yields dicts — the router wraps each with SSE format
- **GOTCHA**: asyncpg `date` objects need `.isoformat()` to serialize to JSON
- **GOTCHA**: Claude sometimes wraps JSON in markdown fences — strip them before `json.loads()`
- **VALIDATE**: `cd agent && uv run python -c "from agents.compliance_agent import run_compliance_audit; print('OK')"`

### TASK 2: CREATE agent/routers/compliance.py — Three compliance endpoints

- **IMPLEMENT**:
```python
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from database import get_pool
from models import StaffWithCerts, CertificationResponse
from agents.compliance_agent import run_compliance_audit
from datetime import date
import json

router = APIRouter()


@router.get("/compliance/staff", response_model=list[StaffWithCerts])
async def get_compliance_staff():
    """Return all staff with their certifications and computed status/days."""
    pool = await get_pool()
    today = date.today()

    async with pool.acquire() as conn:
        center = await conn.fetchrow("SELECT id FROM centers LIMIT 1")
        if not center:
            return []
        center_id = center['id']

        staff_rows = await conn.fetch(
            """SELECT id, name, role, email, phone, is_active, is_on_call
               FROM staff WHERE center_id=$1 AND is_active=TRUE
               ORDER BY name""",
            center_id
        )

        result = []
        for s in staff_rows:
            cert_rows = await conn.fetch(
                """SELECT id, cert_type, issued_date, expiry_date
                   FROM certifications WHERE staff_id=$1
                   ORDER BY cert_type""",
                s['id']
            )
            certs = []
            for c in cert_rows:
                days = (c['expiry_date'] - today).days
                if days < 0:
                    status = 'expired'
                elif days <= 60:
                    status = 'expiring_soon'
                else:
                    status = 'current'
                certs.append(CertificationResponse(
                    id=str(c['id']),
                    cert_type=c['cert_type'],
                    issued_date=c['issued_date'],
                    expiry_date=c['expiry_date'],
                    status=status,
                    days_until_expiry=days,
                ))
            result.append(StaffWithCerts(
                id=str(s['id']),
                name=s['name'],
                role=s['role'],
                email=s['email'],
                phone=s['phone'],
                is_active=s['is_active'],
                is_on_call=s['is_on_call'],
                certifications=certs,
            ))

    return result


@router.post("/compliance/audit/run")
async def run_audit():
    """Stream a Claude-powered compliance audit as SSE."""
    async def event_generator():
        async for event in run_compliance_audit():
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/compliance/report")
async def get_compliance_report():
    """Generate and return a pre-inspection readiness report as plain text."""
    pool = await get_pool()
    today = date.today()

    async with pool.acquire() as conn:
        center = await conn.fetchrow(
            "SELECT name, state, license_number, director_name, licensed_capacity FROM centers LIMIT 1"
        )
        if not center:
            return {"report": "No center data found."}

        center_id_row = await conn.fetchrow("SELECT id FROM centers LIMIT 1")
        center_id = center_id_row['id']

        staff_rows = await conn.fetch(
            """SELECT id, name, role FROM staff
               WHERE center_id=$1 AND is_active=TRUE ORDER BY name""",
            center_id
        )

        lines = [
            f"# Pre-Inspection Compliance Report",
            f"**Center:** {center['name']}",
            f"**State:** {center['state']}",
            f"**License Number:** {center['license_number'] or 'N/A'}",
            f"**Director:** {center['director_name']}",
            f"**Licensed Capacity:** {center['licensed_capacity']}",
            f"**Report Date:** {today.isoformat()}",
            "",
            "---",
            "",
            "## Staff Certification Status",
            "",
        ]

        issues = []

        for s in staff_rows:
            lines.append(f"### {s['name']} ({s['role'].replace('_', ' ').title()})")
            cert_rows = await conn.fetch(
                "SELECT cert_type, expiry_date FROM certifications WHERE staff_id=$1",
                s['id']
            )
            for c in cert_rows:
                days = (c['expiry_date'] - today).days
                if days < 0:
                    status_str = f"❌ EXPIRED ({abs(days)} days ago)"
                    issues.append(f"CRITICAL: {s['name']} — {c['cert_type']} expired {abs(days)} days ago")
                elif days <= 30:
                    status_str = f"⚠️  Expiring in {days} days ({c['expiry_date'].isoformat()})"
                    issues.append(f"WARNING: {s['name']} — {c['cert_type']} expires in {days} days")
                elif days <= 60:
                    status_str = f"⚠️  Expiring in {days} days ({c['expiry_date'].isoformat()})"
                    issues.append(f"NOTICE: {s['name']} — {c['cert_type']} expires in {days} days")
                else:
                    status_str = f"✅ Current (expires {c['expiry_date'].isoformat()})"
                lines.append(f"- **{c['cert_type'].replace('_', ' ').title()}**: {status_str}")
            lines.append("")

        if issues:
            lines.extend([
                "---",
                "",
                "## Issues Requiring Attention",
                "",
            ])
            for issue in issues:
                lines.append(f"- {issue}")
        else:
            lines.extend(["---", "", "## ✅ No Issues Found", "", "All certifications are current."])

    report_text = "\n".join(lines)
    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(content=report_text, media_type="text/plain")
```
- **GOTCHA**: `run_compliance_audit()` is an `async for` generator — wrap in `async def event_generator()` inside the route
- **GOTCHA**: SSE format requires exactly `\n\n` after each event, not just `\n`
- **GOTCHA**: `PlainTextResponse` for the report so browser downloads it cleanly
- **VALIDATE**: `cd agent && uv run python -c "from routers.compliance import router; print('OK')"`

### TASK 3: UPDATE agent/main.py — Register compliance router

- **IMPLEMENT**: Read `agent/main.py`. Add after the dashboard router:
```python
from routers import compliance
app.include_router(compliance.router, prefix="/api")
```
- **VALIDATE**: `cd agent && uv run python -c "from main import app; print([r.path for r in app.routes if 'compliance' in r.path])"` should show the three compliance routes

### TASK 4: UPDATE frontend/src/lib/api.ts — Append compliance types and methods

- **IMPLEMENT**: Read the file first. APPEND (do not replace):

After the `DashboardData` interface, add:
```ts
export interface CertificationItem {
  id: string
  cert_type: 'cpr_first_aid' | 'background_check' | 'state_license' | 'continuing_ed' | 'food_handler'
  issued_date: string | null
  expiry_date: string
  status: 'current' | 'expiring_soon' | 'expired'
  days_until_expiry: number
}

export interface StaffWithCerts {
  id: string
  name: string
  role: string
  email: string | null
  phone: string | null
  is_active: boolean
  is_on_call: boolean
  certifications: CertificationItem[]
}

export type AuditEventType = 'loaded' | 'calling_claude' | 'parsed' | 'alert_saved' | 'complete' | 'error'

export interface AuditEvent {
  event: AuditEventType
  staff_count?: number
  alerts_found?: number
  alerts_generated?: number
  severity?: 'critical' | 'warning' | 'info'
  staff_name?: string
  cert_type?: string
  days_until_expiry?: number
  title?: string
  message?: string
}
```

Add to the `api` object:
```ts
getComplianceStaff: () => apiFetch<StaffWithCerts[]>('/api/compliance/staff'),
getComplianceReport: () => apiFetch<string>('/api/compliance/report'),
async *streamAudit(): AsyncGenerator<AuditEvent> {
  const res = await fetch('/api/compliance/audit/run', { method: 'POST' })
  if (!res.ok || !res.body) throw new Error('Audit stream failed')
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const chunks = buffer.split('\n\n')
    buffer = chunks.pop() ?? ''
    for (const chunk of chunks) {
      const line = chunk.trim()
      if (line.startsWith('data: ')) {
        yield JSON.parse(line.slice(6)) as AuditEvent
      }
    }
  }
},
```
- **GOTCHA**: `streamAudit` is an `async generator method` in the `api` object — this is valid TypeScript
- **VALIDATE**: `cd frontend && ~/.bun/bin/bun run build 2>&1 | grep -i error` — zero errors

### TASK 5: CREATE frontend/src/components/compliance/CertBadge.tsx — Status cell

- **IMPLEMENT**:
```tsx
import { cn } from '@/lib/utils'
import type { CertificationItem } from '@/lib/api'

const CERT_LABELS: Record<string, string> = {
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

export { CERT_LABELS }
```
- **VALIDATE**: File compiles — no TypeScript errors

### TASK 6: CREATE frontend/src/components/compliance/CertTracker.tsx — Staff × cert table

- **IMPLEMENT**:
```tsx
import { type StaffWithCerts, type CertificationItem } from '@/lib/api'
import { CertBadge, CERT_LABELS } from './CertBadge'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Table, TableBody, TableCell, TableHead, TableHeader, TableRow
} from '@/components/ui/table'

const CERT_TYPES = [
  'cpr_first_aid',
  'background_check',
  'state_license',
  'continuing_ed',
  'food_handler',
] as const

type CertTypeKey = typeof CERT_TYPES[number]

interface Props {
  staff: StaffWithCerts[]
  loading: boolean
  issuesOnly: boolean
}

function hasIssue(s: StaffWithCerts) {
  return s.certifications.some(c => c.status === 'expired' || c.status === 'expiring_soon')
}

export function CertTracker({ staff, loading, issuesOnly }: Props) {
  const displayed = issuesOnly ? staff.filter(hasIssue) : staff

  if (loading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3, 4, 5].map(i => (
          <Skeleton key={i} className="h-12 w-full bg-slate-800" />
        ))}
      </div>
    )
  }

  if (displayed.length === 0) {
    return (
      <div className="text-center py-12 text-slate-400">
        {issuesOnly
          ? '✅ No certification issues found — all staff are current'
          : 'No staff records found'}
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <Table>
        <TableHeader>
          <TableRow className="border-slate-700 hover:bg-transparent">
            <TableHead className="text-slate-400 font-medium w-48">Staff Member</TableHead>
            <TableHead className="text-slate-400 font-medium w-24">Role</TableHead>
            {CERT_TYPES.map(type => (
              <TableHead key={type} className="text-slate-400 font-medium text-center min-w-[100px]">
                {CERT_LABELS[type]}
              </TableHead>
            ))}
          </TableRow>
        </TableHeader>
        <TableBody>
          {displayed.map(member => {
            const certMap = new Map<string, CertificationItem>()
            member.certifications.forEach(c => certMap.set(c.cert_type, c))
            const hasAnyIssue = hasIssue(member)

            return (
              <TableRow
                key={member.id}
                className={`border-slate-700 transition-colors ${
                  hasAnyIssue ? 'bg-slate-800/50' : 'hover:bg-slate-800/30'
                }`}
              >
                <TableCell className="font-medium text-white">{member.name}</TableCell>
                <TableCell className="text-slate-400 text-xs capitalize">
                  {member.role.replace(/_/g, ' ')}
                </TableCell>
                {CERT_TYPES.map(type => (
                  <TableCell key={type} className="text-center">
                    <CertBadge cert={certMap.get(type)} />
                  </TableCell>
                ))}
              </TableRow>
            )
          })}
        </TableBody>
      </Table>
    </div>
  )
}
```
- **VALIDATE**: File compiles — no TypeScript errors

### TASK 7: UPDATE frontend/src/pages/Compliance.tsx — Full implementation

- **IMPLEMENT**: Replace the stub entirely:
```tsx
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
```
- **GOTCHA**: `for await ... of api.streamAudit()` requires `api.streamAudit` to be an async generator — verify the method is defined correctly in api.ts
- **GOTCHA**: `void handleRunAudit()` and `void handleExport()` — needed for onClick handlers to satisfy TypeScript strict mode
- **GOTCHA**: `Tabs` is used only for its visual TabsList/TabsTrigger filter UI; tab content is handled by `issuesOnly` prop, not `TabsContent`
- **VALIDATE**: `cd frontend && ~/.bun/bin/bun run build 2>&1 | grep -i error` — zero errors

---

## TESTING STRATEGY

### Backend Integration Tests (manual curl)

```bash
# With backend running on port 8000:

# 1. Staff list
curl -s http://localhost:8000/api/compliance/staff | python3 -c "
import json, sys
d = json.load(sys.stdin)
print(f'{len(d)} staff members')
for s in d[:3]:
    certs = [(c['cert_type'], c['status'], c['days_until_expiry']) for c in s['certifications']]
    print(f'  {s[\"name\"]}: {certs}')
"

# 2. Audit run (SSE stream)
curl -s -X POST http://localhost:8000/api/compliance/audit/run

# 3. Inspection report
curl -s http://localhost:8000/api/compliance/report
```

### Frontend Build

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/frontend
~/.bun/bin/bun run build
```

### Edge Cases

- Staff member with NO certifications: all cells show `—` (undefined cert)
- All certs current: "Issues Only" tab shows empty state with ✅
- Claude returns malformed JSON: agent catches `json.loads` error, yields error event
- Backend down during audit stream: frontend catches generator error, shows error log entry
- Duplicate audit run: deduplication prevents double-inserting identical alerts

---

## VALIDATION COMMANDS

### Level 1: Python import checks

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent

uv run python -c "from agents.compliance_agent import run_compliance_audit; print('ComplianceAgent OK')"
uv run python -c "from routers.compliance import router; print('compliance router OK')"
```

### Level 2: Route registration

```bash
cd /Users/jordanmason/WOC/2026/daycare_2/agent
uv run python -c "
from main import app
paths = [r.path for r in app.routes if 'compliance' in r.path]
print(paths)
"
# Expected: ['/api/compliance/staff', '/api/compliance/audit/run', '/api/compliance/report']
```

### Level 3: API endpoints (backend running)

```bash
# Staff list
curl -s http://localhost:8000/api/compliance/staff | python3 -c "
import json, sys; d = json.load(sys.stdin)
print(f'{len(d)} staff')
expiring = [s for s in d if any(c['status'] in ['expired','expiring_soon'] for c in s['certifications'])]
print(f'{len(expiring)} with issues')
"
# Expected: 9 staff, 3 with issues (Maria, James, Lisa)

# SSE audit stream
curl -s -N -X POST http://localhost:8000/api/compliance/audit/run
# Expected: stream of data: {...} lines ending with {"event":"complete","alerts_generated":N}

# Report
curl -s http://localhost:8000/api/compliance/report | head -20
# Expected: markdown-ish text starting with "# Pre-Inspection Compliance Report"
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
1. http://localhost:3010/compliance
2. Table loads with 9 staff rows + 5 cert columns
3. Maria's CPR cell: amber "⚠ 23d"
4. James's Cont. Ed cell: red "EXPIRED"
5. Lisa's State Lic cell: amber "45d"
6. All other cells: green "OK" dots
7. "Issues Only" tab: shows only 3 staff with issues
8. Click "Run Audit": log panel appears, streams events, ends with "Audit complete"
9. Click "Export Report": .txt file downloads
```

---

## ACCEPTANCE CRITERIA

- [ ] `GET /api/compliance/staff` returns all 9 staff with computed cert statuses
- [ ] Maria Rodriguez's CPR cert shows `status: "expiring_soon"`, `days_until_expiry: 23`
- [ ] James Thompson's continuing_ed shows `status: "expired"`, `days_until_expiry: -45`
- [ ] `POST /api/compliance/audit/run` streams SSE events and calls Claude
- [ ] Audit saves new alerts to DB (deduplicates — second run doesn't double-insert)
- [ ] `GET /api/compliance/report` returns plain text compliance summary
- [ ] `bun run build` passes with zero TypeScript errors
- [ ] Compliance page loads cert table with all 9 staff rows
- [ ] CertBadge renders green/amber/red correctly for each status
- [ ] "Issues Only" filter shows only staff with expired/expiring certs
- [ ] "Run Audit" button streams live log events to the audit panel
- [ ] "Export Report" downloads a .txt file
- [ ] Summary stats cards show correct counts (expired, expiring, staff with issues)
- [ ] Audit log panel appears during and after audit run
- [ ] Build passes, no console errors in browser

---

## COMPLETION CHECKLIST

- [ ] `agent/agents/compliance_agent.py` created with async generator
- [ ] `agent/routers/compliance.py` created with 3 endpoints
- [ ] `agent/main.py` updated with compliance router registration
- [ ] `frontend/src/lib/api.ts` updated with compliance interfaces + streamAudit
- [ ] `frontend/src/components/compliance/CertBadge.tsx` created
- [ ] `frontend/src/components/compliance/CertTracker.tsx` created
- [ ] `frontend/src/pages/Compliance.tsx` replaced with full implementation
- [ ] Python import checks pass
- [ ] Route registration verified
- [ ] API endpoints return correct data
- [ ] Frontend build passes (Node 22 required)
- [ ] Manual browser test passes all steps

---

## NOTES

**Node version:** `bun run build` requires Node 22. In the execution environment, run `source ~/.zshrc && nvm use 22` before running build commands.

**Async generator in api object:** The `streamAudit` method is defined as `async *streamAudit()` inside the `api` object literal. This is valid TypeScript/JavaScript but uncommon — if the compiler complains, extract it as a standalone exported function: `export async function* streamAuditStream()`.

**Claude response parsing:** Claude occasionally wraps JSON in markdown code fences (` ```json ... ``` `). The agent strips these. However, if Claude returns an explanation before the JSON, `json.loads` will fail. The `try/except` block catches this and yields an error event.

**SSE with POST:** `EventSource` only supports GET. The frontend uses `fetch` with `ReadableStream` reader to consume a POST SSE. This is the correct pattern for POST-triggered streams.

**Deduplication logic:** The audit uses `title` + `severity` for deduplication. Since `title = f"{cert_type} — {staff_name}"`, this is specific enough to prevent exact duplicates. Running the audit twice on the same day will not double-insert alerts.

**`days_until_expiry` on `GET /api/compliance/staff`:** Always recomputed from `expiry_date - date.today()` — never trusts the stored `status` column which may be stale. The stored `status` was set at seed time and won't update automatically.

**Confidence Score: 8/10** — SSE streaming with async generators has some complexity, and Claude JSON parsing has edge cases. Both are handled explicitly. Main risks: TypeScript strict mode issues with async generator method syntax, and the `nvm use 22` requirement for the build step.
