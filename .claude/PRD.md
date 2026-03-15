# ChildcareOS — Product Requirements Document

## 1. Executive Summary

ChildcareOS is an agentic operations platform that acts as a 24/7 AI operations director for childcare centers. Unlike passive record-keeping tools (Brightwheel, Procare) that store data and wait for humans to act, ChildcareOS continuously monitors every dimension of a center — compliance, ratios, communications, and finances — and proactively surfaces alerts, generates documents, and takes autonomous action while the director is where they actually want to be: in the classroom with children.

The platform's core differentiator is its agent layer: three specialized AI agents (Compliance, Ratio, Report) run continuously in the background and push prioritized, actionable intelligence to the director's command center. Every alert includes a one-click action. Every report is already written. Every potential violation is flagged before it becomes a problem.

**MVP Goal:** Deliver a fully functional five-screen web application — Dashboard, Compliance, Staff Ratios, Parent Reports, and Alerts — backed by a real PostgreSQL database and live Claude-powered agents, demonstrating the core value proposition to childcare center directors in a compelling live demo.

---

## 2. Mission

**Mission Statement:** Eliminate the administrative burden crushing childcare directors so they can lead from the classroom, not the office.

**Core Principles:**

1. **Proactive over reactive** — Surface problems before they become violations, not after.
2. **One-click action** — Every alert comes with a resolution action, never just information.
3. **Agents do the work** — Directors review and approve; AI generates, monitors, and drafts.
4. **Real-time truth** — Ratio status, compliance status, and enrollment are always current.
5. **Built for directors, not technologists** — Clean, visual, opinionated UI with zero configuration required.

---

## 3. Target Users

### Primary Persona: The Childcare Center Director

**Profile:**
- Age 30–55, typically a former early childhood educator promoted into administration
- Manages a center with 20–80 enrolled children and 6–15 staff members
- Responsible for licensing compliance, staff management, parent communication, and financial health
- Low-to-moderate technical comfort; comfortable with smartphones and basic web apps
- Currently uses a combination of spreadsheets, sticky notes, and manual calendar reminders for compliance tracking

**Pain Points:**
- **Compliance anxiety:** CPR certs, background checks, and state licenses tracked in spreadsheets — expiration discovered after the fact
- **Ratio firefighting:** Staff call-outs create legal exposure; substitute coordination is manual and stressful
- **Parent communication:** Parents expect daily updates; teachers don't have time to write them
- **Financial opacity:** Most directors don't know their real break-even occupancy rate or whether they're on track

**The Reality:**
- Directors spend 30–40% of their time on administrative tasks instead of being with children
- 47% of early childhood educators reported being more burned out in 2025 than the prior year
- Labor costs represent ~48% of revenue with razor-thin margins
- Non-compliance with state licensing can result in fines or center closure

### Secondary Persona: Owner-Operators

Multi-site owners who need portfolio-level visibility across centers, with rollup metrics and cross-site staff sharing (post-MVP).

---

## 4. MVP Scope

### Core Functionality

✅ Director Command Center dashboard with health score and top alerts
✅ Compliance & Licensing Agent — cert tracking, audit runs, inspection reports
✅ Staff Ratio Compliance Monitor — real-time room-by-room ratio status
✅ Parent Daily Report Generator — Claude-written per-child narratives
✅ Proactive Alerts Feed — prioritized, actionable alerts from all agents
✅ Demo data seeder for Sunshine Learning Center (Orlando, FL)
✅ SSE streaming for agent runs (compliance audit, report generation)
✅ Staff call-out flow with substitute finder and draft message

### Technical

✅ React 19 + Vite frontend on port 3010
✅ FastAPI Python backend on port 8000
✅ PostgreSQL database with full schema
✅ Claude Sonnet 4.6 integration via Anthropic SDK
✅ Shadcn/ui component library with dark theme
✅ Server-Sent Events for real-time agent streaming

### Out of Scope (Future Phases)

❌ Multi-site / portfolio view for owner-operators
❌ Real parent-facing mobile app or notification delivery
❌ Actual email/SMS sending (MVP marks as "sent" without delivery)
❌ Billing and tuition collection
❌ Scheduling and shift management
❌ State regulation change monitoring (agent stub only in MVP)
❌ Authentication / multi-tenant user management
❌ Background check submission integration
❌ Third-party calendar integration
❌ Mobile responsive design (MVP targets desktop 1280px+)

---

## 5. User Stories

**1. Compliance at a Glance**
As a director, I want to see every staff member's certification status in one table with color-coded indicators, so that I never discover an expired certification during a state inspection.
> *Example: Maria's CPR row shows amber "23 days" badge. James's continuing-ed row shows red "EXPIRED."*

**2. Automated Compliance Audit**
As a director, I want to trigger a compliance audit with one click and have the AI review all certifications, so that I get a prioritized alert list without manually reviewing spreadsheets.
> *Example: "Run Audit" button streams live progress — "Checking 9 staff members… 2 issues found" — then populates the alerts feed.*

**3. Pre-Inspection Report**
As a director, I want to export a compliance summary document in seconds before a state inspection, so that I can hand the inspector a clean, professional document without last-minute scrambling.
> *Example: "Export Report" downloads a formatted document listing all staff certs, their status, and any outstanding issues.*

**4. Real-Time Ratio Monitoring**
As a director, I want to see the current staff-to-child ratio for every room on one screen, so that I know immediately if I'm at risk of a ratio violation.
> *Example: Toddler Room B shows amber "WATCH — 11 children / 2 staff, 1 call-out from violation."*

**5. Call-Out Response**
As a director, I want the system to find my best available substitute and draft a contact message when a staff member calls out, so that I spend 30 seconds on coverage instead of 30 minutes.
> *Example: Staff calls out at 6am. Director clicks "Report Call-Out," selects the staff member, and receives a ranked list of available subs with a pre-drafted text message.*

**6. AI-Written Daily Parent Reports**
As a director, I want Claude to write personalized daily updates for every child from existing check-in and meal data, so that parents receive warm, specific narratives every day without adding work for teachers.
> *Example: "Emma had a wonderful morning! She dove right into the finger-painting activity and showed off her blue butterfly to everyone. She finished her full lunch and napped from 1:15–2:45pm."*

**7. Actionable Alerts Feed**
As a director, I want a prioritized feed of everything that needs my attention — compliance, ratios, enrollment, communication — with one-click resolution actions, so that nothing falls through the cracks.
> *Example: Critical (red): "James's continuing education EXPIRED" → [View Cert]. Warning (amber): "Maria's CPR expires in 23 days" → [Send Reminder].*

**8. Center Health Score**
As a director, I want a single 0–100 health score for my center that reflects compliance, occupancy, and ratio status, so that I can assess overall center health in one glance.
> *Example: Score of 87 with breakdown: compliance clean (+40), occupancy 81% (+24.3), all ratios OK (+30).*

**Technical Story: Agent Streaming**
As a developer, I want agent runs to stream progress via SSE so that the UI shows live feedback during long-running AI operations instead of a spinner with no feedback.

---

## 6. Core Architecture & Patterns

### High-Level Architecture

```
Browser (React + Vite)
        │ REST + SSE
FastAPI Backend (Python)
   ├── Agent Layer (Claude Sonnet 4.6)
   │     ├── ComplianceAgent
   │     ├── RatioAgent
   │     └── ReportAgent
   └── REST API Routers
        │ asyncpg / SQL
PostgreSQL Database (Neon)
```

### Directory Structure

```
childcare-os/
├── frontend/                    # React + Vite + Bun
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/              # Shadcn base components
│   │   │   ├── dashboard/       # command-center, health-score, quick-stats
│   │   │   ├── compliance/      # cert-tracker, cert-badge, inspection-report
│   │   │   ├── ratio/           # ratio-monitor, room-card, callout-panel
│   │   │   ├── reports/         # report-generator, report-card, send-panel
│   │   │   └── alerts/          # alerts-feed, alert-item
│   │   ├── pages/               # Dashboard, Compliance, Ratios, Reports, Alerts
│   │   ├── lib/
│   │   │   ├── api.ts           # typed fetch + SSE wrappers
│   │   │   └── utils.ts
│   │   ├── App.tsx              # Router + sidebar layout
│   │   └── main.tsx
│   ├── vite.config.ts           # port 3010
│   └── package.json
├── agent/                       # Python FastAPI + Agents
│   ├── main.py                  # FastAPI app + CORS
│   ├── database.py              # asyncpg connection pool
│   ├── models.py                # Pydantic models
│   ├── seed.py                  # Demo data seeder
│   ├── agents/
│   │   ├── compliance_agent.py
│   │   ├── ratio_agent.py
│   │   └── report_agent.py
│   ├── routers/
│   │   ├── dashboard.py
│   │   ├── compliance.py
│   │   ├── ratio.py
│   │   ├── reports.py
│   │   └── alerts.py
│   └── pyproject.toml
├── .env                         # copied from ../../.env
└── README.md
```

### Key Design Patterns

- **Agent-first:** Business logic lives in agents; routers are thin wrappers
- **SSE for long ops:** All multi-step agent runs stream progress events; no polling
- **Database as source of truth:** Agents read from and write alerts back to DB; no in-memory state
- **Seed-on-empty:** Database auto-seeds Sunshine Learning Center on first startup if centers table is empty
- **Pydantic everywhere:** All API request/response shapes are typed Pydantic models

---

## 7. Features

### 7.1 Director Command Center (Dashboard)

**Purpose:** Single-glance center status. Director opens this first every morning.

**Components:**
- **Health Score Ring** — circular progress 0–100, color transitions green→amber→red
  - Formula: `(no_critical_alerts ? 40 : 0) + (occupancy_pct / 100 * 30) + (all_ratios_ok ? 30 : 0)`
- **Quick Stats Row** — Today's enrollment vs licensed capacity, active alerts count by severity, staff on duty vs needed, weekly revenue vs target
- **Top Alerts Preview** — First 3 unresolved alerts by severity with one-click action buttons
- **Greeting** — Personalized: "Good morning, Sarah. Here's your center status."
- **Auto-refresh:** Every 60 seconds

### 7.2 Compliance & Licensing Agent

**Purpose:** Eliminates compliance anxiety; removes the "I forgot" failure mode.

**Components:**
- **Cert Tracker Table** — Staff rows × Cert columns (CPR/First Aid, Background Check, State License, Continuing Ed, Food Handler)
- **Cert Badge** — Color-coded: green (current), amber (expiring ≤60 days with day count), red (EXPIRED)
- **Run Audit Button** — Triggers ComplianceAgent via SSE stream; shows live progress and alert count
- **Export Report Button** — Downloads pre-inspection readiness report as formatted text
- **Filter** — All Staff / Issues Only toggle

**Agent behavior:**
- Loads all staff + certifications from DB
- Calls Claude with COMPLIANCE_AUDIT_PROMPT including state-specific requirements
- Parses JSON response into Alert objects; deduplicates by staff_id + cert_type + severity
- Auto-runs on server startup if no compliance alerts exist

### 7.3 Staff Ratio Compliance Monitor

**Purpose:** Legal compliance. One missed ratio violation can result in a citation.

**Components:**
- **Room Grid** — Card per room showing: room name, age group, children present, staff present, required ratio, status badge
- **Status Badge** — `IN RATIO` (green) / `WATCH` (amber) / `OUT OF RATIO` (red)
- **Capacity Bar** — Visual progress bar of current children vs licensed capacity
- **Report Call-Out Modal** — Select staff member → see top 3 available substitutes → pre-drafted contact message
- **Auto-refresh:** Every 30 seconds

**Ratio requirements (Florida):**
| Age Group | Ratio |
|-----------|-------|
| Infant (0–12 mo) | 1:4 |
| Toddler (12–24 mo) | 1:6 |
| Preschool (2–3 yr) | 1:11 |
| Pre-K (4–5 yr) | 1:20 (VPK: 1:10) |

**Status logic:**
- `out_of_ratio`: `staff_present < ceil(children_present / max_ratio)`
- `warning`: currently in ratio but one staff absence would cause violation
- `in_ratio`: compliant with buffer

### 7.4 Parent Daily Report Generator

**Purpose:** Parents get personalized daily updates; teachers spend zero time writing.

**Components:**
- **Generate All Button** — Triggers ReportAgent for all checked-in children via SSE stream
- **Live Progress List** — "Generating Emma's report… ✓" streaming line-by-line
- **Report Cards** — Child name, mood emoji, narrative preview, sent/unsent status
- **Edit Mode** — Inline textarea to modify narrative before sending
- **Send / Send All** — Marks sent_at timestamp (delivery is simulated in MVP)

**Agent behavior:**
- Loads child record, attendance, meal records, activity logs from DB
- Calls Claude with DAILY_REPORT_PROMPT including child-specific context
- Returns warm 2–3 sentence narrative; skips children with no attendance record

### 7.5 Proactive Alerts Feed

**Purpose:** Unified actionable inbox for everything the agents surface.

**Components:**
- **Grouped Sections** — Critical / Warnings / Info, ordered by severity then timestamp
- **Alert Item** — Severity icon + colored left border, title, body text, relative timestamp, action button
- **Action Button** — Label from alert record (e.g., "Send Reminder", "View Cert", "Contact Family")
- **Resolve Button** — Dismisses alert, moves to Resolved tab
- **Filter Tabs** — All / Critical / Warnings / Info / Resolved
- **Empty State** — Checkmark + "No active alerts" when all resolved

---

## 8. Technology Stack

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19 | UI framework |
| Vite | Latest | Build tool + dev server (port 3010) |
| Bun | Latest | Runtime + package manager |
| TypeScript | Latest | Type safety |
| Tailwind CSS | v3 | Utility-first styling |
| Shadcn/ui | Latest | Component library (dark theme, slate base) |
| React Router | v6 | Client-side routing |
| Recharts | Latest | Dashboard charts |
| Framer Motion | Latest | Entrance animations |
| Lucide React | Latest | Icons |

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Language |
| FastAPI | Latest | API framework |
| uv | Latest | Package manager |
| uvicorn | Latest | ASGI server |
| asyncpg | Latest | Async PostgreSQL driver |
| Anthropic SDK | Latest | Claude API client |
| Pydantic | v2 | Request/response validation |
| python-dotenv | Latest | Environment config |

### Infrastructure
| Service | Purpose |
|---------|---------|
| PostgreSQL (Neon) | Primary database |
| Claude Sonnet 4.6 (`claude-sonnet-4-6`) | Agent LLM |

---

## 9. Security & Configuration

### Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=     # Claude API key
POSTGRES_URL=          # PostgreSQL connection string (Neon or local)

# Optional
BACKEND_PORT=8000      # FastAPI server port (default: 8000)
NODE_ENV=development   # Development/production mode
```

**Note:** Copy `.env` from `../../.env`. Do not modify or commit env files.

### Configuration
- Frontend dev server: **port 3010** (3000 is reserved)
- Backend server: **port 8000**
- CORS: Backend allows requests from `http://localhost:3010`
- Frontend API base URL: `VITE_API_URL` env var, defaults to `http://localhost:8000`

### Security Scope (MVP)

**In scope:**
- Environment variable–based secret management (no secrets in code)
- SQL parameterization via asyncpg (no string interpolation in queries)
- Input validation via Pydantic on all API endpoints

**Out of scope (MVP):**
- Authentication and session management
- Multi-tenant data isolation
- HTTPS / TLS termination
- Rate limiting
- Audit logging

---

## 10. API Specification

### Dashboard

```
GET /api/dashboard
Response: {
  health_score: number,           // 0-100
  enrollment: {
    enrolled: number,
    licensed_capacity: number,
    occupancy_pct: number
  },
  alerts_summary: {
    critical: number,
    warning: number,
    info: number
  },
  staff_status: {
    scheduled_today: number,
    checked_in: number,
    needed_for_current_enrollment: number
  },
  top_alerts: Alert[],            // first 3 unresolved by severity
  director_name: string
}
```

### Compliance

```
GET /api/compliance/staff
Response: StaffWithCerts[]
// Each: { staff_id, name, role, certifications: [{ type, expiry, status, days_until_expiry }] }

POST /api/compliance/audit/run
Response: SSE stream
// Events: { event: "checking", staff_name: "..." }
//         { event: "alert", severity: "...", message: "..." }
//         { event: "complete", alerts_generated: number }

GET /api/compliance/report
Response: string (markdown text — download as .txt)

POST /api/compliance/certifications/{cert_id}
Body: { expiry_date: string, status: "current" | "expiring_soon" | "expired" }
Response: { success: true }
```

### Ratios

```
GET /api/ratio/current
Response: RoomStatus[]
// Each: {
//   room_id, name, age_group,
//   children_present, staff_present,
//   required_ratio_staff, required_ratio_children,
//   status: "in_ratio" | "warning" | "out_of_ratio",
//   licensed_capacity
// }

POST /api/ratio/callout
Body: { staff_id: string, date: string }
Response: {
  substitute_options: [{ name, phone, is_on_call, availability_note }],
  draft_message: string
}
```

### Reports

```
GET /api/reports/today
Response: ReportStatus[]
// Each: { child_id, name, room_name, report_status: "generated"|"pending"|"sent",
//         narrative: string|null, sent_at: string|null, mood: string|null }

POST /api/reports/generate
Body: { child_ids: string[] | "all" }
Response: SSE stream
// Events: { event: "generating", child_name: "...", child_id: "..." }
//         { event: "complete", report_id: "...", child_id: "...", narrative: "..." }
//         { event: "done", total: number }

POST /api/reports/{report_id}/send
Response: { sent_to: string, sent_at: string }
```

### Alerts

```
GET /api/alerts?severity=critical|warning|info&resolved=false
Response: Alert[]
// Each: { id, severity, category, title, body, action_label,
//         action_url, is_resolved, created_at, resolved_at }

POST /api/alerts/{alert_id}/resolve
Response: { resolved_at: string }

POST /api/agents/compliance/run
Response: SSE stream (same format as POST /api/compliance/audit/run)
```

### Utility

```
POST /api/seed
Response: { seeded: true, message: "Sunshine Learning Center created" }

GET /health
Response: { status: "ok" }
```

---

## 11. Data Model

```sql
centers        (id, name, licensed_capacity, state, license_number, director_name, created_at)
rooms          (id, center_id, name, age_group, licensed_capacity, required_ratio_staff, required_ratio_children)
staff          (id, center_id, name, role, email, phone, hire_date, is_active, is_on_call)
certifications (id, staff_id, cert_type, issued_date, expiry_date, status, document_url)
children       (id, center_id, room_id, first_name, last_name, date_of_birth, enrollment_status,
                parent_name, parent_email, parent_phone, subsidy_type)
attendance     (id, child_id, date, check_in_time, check_out_time, is_present)
staff_attendance (id, staff_id, room_id, date, clock_in, clock_out, is_present)
daily_reports  (id, child_id, date, narrative, meals, nap_start, nap_end, mood, activities, sent_at)
alerts         (id, center_id, severity, category, title, body, action_label, action_url,
                is_resolved, created_at, resolved_at)
```

---

## 12. Success Criteria

### MVP Definition of Done

The MVP is successful when a live demo can be run front-to-back without errors, demonstrating clear AI-driven value at each step.

### Functional Requirements

✅ Dashboard loads with real database data — health score, enrollment, alerts, staff status
✅ Compliance page shows all staff with color-coded certification status
✅ Compliance audit agent calls Claude and generates alerts correctly
✅ Ratio monitor shows live room status with correct compliance calculation
✅ Call-out flow identifies a substitute and generates a draft message
✅ Report generator uses Claude to write personalized per-child narratives
✅ SSE streaming works for both audit and report generation — live progress visible
✅ Alerts feed shows all agent-generated alerts grouped by severity with resolve actions
✅ Demo scenario plays out cleanly on first load (Maria warning, James critical, Toddler Room B watch)
✅ Database resets cleanly via `POST /api/seed`

### Quality Indicators

- No console errors on any of the 5 pages
- Health score calculation produces ~87/100 with demo data
- All SSE streams complete without hanging
- Dark theme consistent across all pages (no light-mode artifacts)
- Tested on Chrome and Safari at 1280px and 1440px

### UX Goals

- Director understands the health score without explanation
- Alert actions require exactly one click to trigger
- Report generation streaming feels alive (not a static spinner)
- Compliance table is scannable in under 10 seconds

---

## 13. Implementation Phases

### Phase 1: Foundation (Setup + Database)
**Goal:** Both servers running with populated database and health check passing.

Deliverables:
✅ Vite frontend running on port 3010
✅ Tailwind CSS + Shadcn/ui dark theme configured
✅ FastAPI backend running on port 8000 with CORS
✅ PostgreSQL schema created (all 9 tables)
✅ Seed script creates Sunshine Learning Center with all demo scenarios
✅ Auto-seed on empty database

**Validation:** `GET /health` returns 200; `GET /api/dashboard` returns seeded data.

---

### Phase 2: Backend API Layer
**Goal:** All API endpoints implemented and returning correct data.

Deliverables:
✅ Pydantic models for all data types
✅ `GET /api/dashboard` — aggregated health score, enrollment, alerts, staff
✅ `GET /api/compliance/staff` — staff with computed cert statuses
✅ `GET /api/ratio/current` — room ratio status from live attendance
✅ `POST /api/ratio/callout` — substitute finder
✅ `GET /api/reports/today` — report status per child
✅ `GET /api/alerts` — filtered, sorted alert feed
✅ `POST /api/alerts/{id}/resolve`

**Validation:** All endpoints return correct data shapes; Postman/curl tests pass.

---

### Phase 3: Agent Layer
**Goal:** All three agents running, calling Claude, and persisting results.

Deliverables:
✅ ComplianceAgent — loads staff/certs, calls Claude, saves alerts, deduplicates
✅ `POST /api/compliance/audit/run` — SSE stream with live progress
✅ ReportAgent — loads child data, calls Claude, saves narrative to daily_reports
✅ `POST /api/reports/generate` — SSE stream per child
✅ RatioAgent — calculates ratio status, creates alerts for warning/critical rooms
✅ `POST /api/ratio/callout` — calls Claude to draft substitute message
✅ Auto-compliance audit on startup

**Validation:** Run audit → 5+ alerts generated matching demo scenarios; generate reports → warm narratives in DB.

---

### Phase 4: Frontend UI
**Goal:** All 5 pages fully functional, dark-themed, and demo-ready.

Deliverables:
✅ App shell with sidebar navigation and alert badge count
✅ Dashboard page — health ring, quick stats, top alerts preview
✅ Compliance page — cert tracker table, audit button with SSE, export button
✅ Ratio Monitor page — room cards with call-out modal
✅ Parent Reports page — generate all with SSE streaming progress
✅ Alerts Feed page — grouped by severity, resolve actions
✅ API client module (`src/lib/api.ts`) with all typed fetch functions
✅ Framer Motion entrance animations
✅ Loading skeletons on all data-fetching pages
✅ Demo flow verified end-to-end

**Validation:** Full demo script runs without errors on Chrome and Safari.

---

## 14. Future Considerations

### Post-MVP Enhancements

**Multi-site Portfolio View**
Owner-operators with 2+ centers need a rollup dashboard showing aggregate health scores, cross-site compliance gaps, and staff sharing opportunities.

**Real Parent Communication**
Integrate SendGrid or Twilio to actually deliver daily reports via email or SMS. Add parent portal for report history.

**Tuition & Financial Tracking**
Track tuition payments, CCDF subsidy status, VPK reimbursements, and true P&L per room. Proactive alerts when a family is 30 days past due.

**Scheduling & Shift Management**
Build a staff scheduling module that the ratio agent can query for future projections ("you'll be short 2 staff next Tuesday").

**State Regulation Change Monitoring**
Agent that monitors state licensing board websites and flags when ratio requirements, cert renewal windows, or inspection criteria change.

**Authentication & Multi-Tenant**
Proper user accounts, center-scoped data isolation, and role-based access (director vs. teacher vs. owner).

**Mobile Companion App**
Push notifications for critical alerts (ratio violation, expired cert) direct to the director's phone. React Native wrapper or PWA.

**Inspection Mode**
Dedicated view optimized for handing tablet to a state inspector — read-only, full cert documentation with document uploads.

---

## 15. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Claude response parsing fails (malformed JSON) | Medium | High — agent generates no alerts | Wrap Claude calls in try/except; implement retry with explicit JSON formatting instruction; fallback to empty alert list with error log |
| SSE stream disconnects mid-run | Medium | Medium — user sees incomplete progress | Frontend EventSource auto-reconnects; backend uses `try/finally` to always send `done` event; store results in DB so refresh recovers state |
| PostgreSQL connection pool exhaustion | Low | High — all endpoints fail | Use asyncpg pool with `min_size=2, max_size=10`; add connection health check on startup; Neon auto-scales |
| Demo data seed produces inconsistent health score | Medium | Medium — demo narrative breaks | Hardcode seed certifications to produce exactly 87/100; add assertion in seed script; document calculation formula |
| Port 3000 conflict causes Vite to fail silently | Low | Low — developer confusion | `vite.config.ts` explicitly sets port 3010 with `strictPort: true` to fail fast rather than auto-increment |

---

## 16. Appendix

### Demo Script

1. **Dashboard** — "Here's your center at a glance. Health score 87 — two things need attention today."
2. **Alerts callout** — "Maria's CPR expires in 23 days. One click sends her a reminder. You didn't have to remember that."
3. **Compliance** — "Every cert, every staff member, color-coded. Hit Export before your next inspection — clean document in 30 seconds."
4. **Ratios** — "Toddler Room B is one call-out from a violation. If someone calls in sick at 6am, the system finds your best sub and drafts the text."
5. **Reports** — "Hit Generate All. Watch it write personalized updates for every child from your existing data. Zero extra work for teachers."
6. **Close** — "Brightwheel tells you what happened. This tells you what to do before it becomes a problem."

### Demo Center: Sunshine Learning Center

- **Location:** Orlando, FL | Licensed Capacity: 52
- **Rooms:** Infant A (8 slots, 1:4), Toddler B (12 slots, 1:6), Preschool 1 (16 slots, 1:10), Pre-K 2 (16 slots, 1:12)
- **Staff:** 9 members, various roles
- **Enrollment:** 42 active, 10 waitlisted
- **Pre-loaded demo scenarios:**
  - Maria's CPR cert expires in 23 days → warning alert
  - James's continuing education expired 45 days ago → critical alert
  - Toddler Room B one absence from ratio violation → warning
  - Thompson family hasn't re-enrolled → info alert
  - 81% occupancy (below 85% break-even) → warning

### Key Dependencies

- Anthropic SDK: `pip install anthropic`
- FastAPI docs: `http://localhost:8000/docs` (auto-generated Swagger)
- Shadcn/ui: `bunx shadcn@latest add <component>`
- Neon PostgreSQL: connection string in `POSTGRES_URL` env var

### Competitive Positioning

| Feature | Brightwheel | Procare | **ChildcareOS** |
|---------|-------------|---------|-----------------|
| Cert tracking | Manual | Manual | **Automated agent** |
| Ratio monitoring | None | Manual | **Real-time + alerts** |
| Parent reports | Teacher writes | Teacher writes | **AI-generated** |
| Proactive alerts | None | None | **Core feature** |
| AI agents | None | None | **All three modules** |
