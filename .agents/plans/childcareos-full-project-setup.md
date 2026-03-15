# Feature: ChildcareOS — Full Project Setup

The following plan should be complete, but validate documentation and codebase patterns before implementing.

Pay special attention to port numbers, directory structure, and package manager choices. The repo already contains a separate Next.js link-in-bio project at the root — ChildcareOS lives in `frontend/` and `agent/` subdirectories only.

## Feature Description

Initialize the complete ChildcareOS project foundation: a React 19 + Vite frontend (Bun runtime, port 3010) and a Python FastAPI backend (uv, port 8000), both connected to a shared PostgreSQL database (Neon). This phase creates all scaffolding, installs all dependencies, defines the full database schema across 9 tables, seeds a realistic demo center (Sunshine Learning Center, Orlando FL), and verifies both servers run cleanly before any feature work begins.

## User Story

As a developer preparing to implement ChildcareOS features,
I want both servers initialized with the full schema and demo data loaded,
So that every subsequent feature can be built against a running, populated system.

## Problem Statement

No `frontend/` or `agent/` directories exist yet. The database schema is undefined. Without this foundation in place, no feature work can begin.

## Solution Statement

Execute the five setup tasks from the PRD task list in order: (1) Vite frontend scaffold, (2) Tailwind + Shadcn/ui dark theme, (3) FastAPI backend with uv, (4) PostgreSQL schema creation, (5) demo data seed script. Each task produces a verifiable artifact before the next begins.

## Feature Metadata

**Feature Type**: New Capability (project initialization)
**Estimated Complexity**: Medium
**Primary Systems Affected**: frontend/, agent/, PostgreSQL database
**Dependencies**: Bun, uv, PostgreSQL (Neon), Node 20+, Python 3.11+

---

## CONTEXT REFERENCES

### Relevant Codebase Files — MUST READ BEFORE IMPLEMENTING

- `app_spec.txt` (lines 1–120) — Full spec: environment variables, ports, tech stack, target audience
- `app_spec.txt` (lines 157–315) — Complete data model for all 9 tables and file structure
- `app_spec.txt` (lines 578–750) — Exact setup task steps to follow verbatim
- `PRD.md` (Section 8) — Technology stack versions table
- `PRD.md` (Section 9) — Security & Configuration, env var names
- `PRD.md` (Section 11) — Full SQL data model reference
- `.env.example` — Template for required env vars (ANTHROPIC_API_KEY, POSTGRES_URL)
- `package.json` — Existing project root package (do NOT modify — this is the link-in-bio app)
- `src/lib/db/schema.ts` — Existing Drizzle schema (link-in-bio) — do NOT touch, for reference only

### New Files to Create

**Frontend (`frontend/`):**
- `frontend/package.json` — Bun/Vite project config
- `frontend/vite.config.ts` — Port 3010, strictPort: true, API proxy to :8000
- `frontend/tailwind.config.js` — Dark mode, slate content paths
- `frontend/components.json` — Shadcn/ui config (dark theme, slate base)
- `frontend/src/index.css` — Tailwind directives + CSS variables
- `frontend/src/main.tsx` — React 19 entry point
- `frontend/src/App.tsx` — Placeholder (will be built in feature phases)
- `frontend/index.html` — Vite HTML entry
- `frontend/bun.lockb` — Bun lockfile (generated)
- `frontend/postcss.config.js` — PostCSS with tailwind + autoprefixer

**Backend (`agent/`):**
- `agent/pyproject.toml` — uv project config with all dependencies
- `agent/main.py` — FastAPI app + CORS middleware (allow port 3010)
- `agent/database.py` — asyncpg connection pool + schema migration runner
- `agent/schema.sql` — All 9 table definitions
- `agent/models.py` — Pydantic v2 models for all data shapes
- `agent/seed.py` — Demo data seeder (Sunshine Learning Center)
- `agent/agents/` — Empty directory placeholder (compliance_agent.py, ratio_agent.py, report_agent.py)
- `agent/routers/` — Empty directory placeholder
- `agent/.python-version` — Python version pin (3.11)
- `.env` — Copied from ../../.env (ANTHROPIC_API_KEY + POSTGRES_URL)

### Relevant Documentation — READ BEFORE IMPLEMENTING

- [Vite Config Reference](https://vitejs.dev/config/) — server.port, server.strictPort, server.proxy
- [Bun + Vite](https://bun.sh/guides/ecosystem/vite) — Using Bun as Vite runtime
- [Shadcn/ui Installation (Vite)](https://ui.shadcn.com/docs/installation/vite) — Exact init steps for non-Next.js
- [Shadcn/ui Theming](https://ui.shadcn.com/docs/theming) — CSS variable system, dark mode
- [uv Project Setup](https://docs.astral.sh/uv/guides/projects/) — uv init, uv add, uv run
- [FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/) — CORSMiddleware configuration
- [asyncpg Connection Pooling](https://magicstack.github.io/asyncpg/current/api/index.html#connection-pools) — create_pool, min_size, max_size
- [Pydantic v2 Models](https://docs.pydantic.dev/latest/concepts/models/) — BaseModel, Literal types, Field

### Patterns to Follow

**Port config (CRITICAL — port 3000 is taken by existing Next.js app):**
```ts
// frontend/vite.config.ts
export default defineConfig({
  server: {
    port: 3010,
    strictPort: true,  // fail fast — do NOT auto-increment to 3011
    proxy: {
      '/api': 'http://localhost:8000'
    }
  }
})
```

**CORS config (backend must allow frontend origin):**
```python
# agent/main.py
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3010"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**asyncpg pool pattern:**
```python
# agent/database.py
pool = None

async def get_pool():
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(
            dsn=os.environ["POSTGRES_URL"],
            min_size=2,
            max_size=10
        )
    return pool
```

**Schema migration on startup:**
```python
# agent/database.py
async def init_db():
    pool = await get_pool()
    schema = open(Path(__file__).parent / "schema.sql").read()
    async with pool.acquire() as conn:
        await conn.execute(schema)
```

**Auto-seed on empty database:**
```python
# agent/main.py - startup event
@app.on_event("startup")
async def startup():
    await init_db()
    pool = await get_pool()
    async with pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM centers")
        if count == 0:
            await seed_database(conn)
```

**Shadcn/ui dark theme init command:**
```bash
# Run from frontend/ directory
bunx shadcn@latest init
# Select: dark theme, slate base color, yes to CSS variables
```

**Shadcn components to install for this project:**
```bash
bunx shadcn@latest add card badge button table progress tabs separator alert skeleton
```

**uv dependency management:**
```bash
uv init
uv add fastapi uvicorn anthropic asyncpg python-dotenv pydantic
```

**Enum pattern for Pydantic models (Python 3.11+):**
```python
from typing import Literal

class Alert(BaseModel):
    severity: Literal["critical", "warning", "info"]
    category: Literal["compliance", "ratio", "enrollment", "financial", "communication"]
```

---

## IMPLEMENTATION PLAN

### Phase 1: Frontend Scaffold

Initialize React 19 + Vite project with Bun, locked to port 3010.

**Tasks:**
- Scaffold Vite project in `frontend/` using Bun
- Configure port 3010 with strictPort
- Install core runtime dependencies
- Verify dev server starts

### Phase 2: Frontend Styling & UI Library

Configure Tailwind CSS v3 dark theme and Shadcn/ui component library.

**Tasks:**
- Install and configure Tailwind with dark mode
- Initialize Shadcn/ui with slate/dark theme
- Install all required Shadcn components
- Verify dark theme renders correctly

### Phase 3: Backend Scaffold

Initialize FastAPI Python project with uv, configure CORS.

**Tasks:**
- Create `agent/` directory with uv project
- Add all Python dependencies
- Create FastAPI app with CORS for port 3010
- Add health check endpoint
- Verify server starts on port 8000

### Phase 4: Database Schema

Define all 9 PostgreSQL tables and wire up asyncpg connection pool.

**Tasks:**
- Copy .env from ../../.env
- Create schema.sql with all table definitions
- Create database.py with asyncpg pool and migration runner
- Test database connection on startup
- Verify all tables created via `\dt`

### Phase 5: Demo Data Seeder

Create seed.py with Sunshine Learning Center and all demo scenarios.

**Tasks:**
- Create seed.py with all data (center, rooms, staff, certs, children, attendance, reports, alerts)
- Wire demo scenarios (Maria CPR 23 days, James expired cont.ed, Toddler Room B watch)
- Add `POST /api/seed` endpoint for demo reset
- Auto-seed on empty database on startup

---

## STEP-BY-STEP TASKS

### TASK 1: CREATE frontend/ — Initialize Vite + React 19 with Bun

- **IMPLEMENT**: Run `bun create vite frontend --template react-ts` from the repo root (`/Users/jordanmason/WOC/2026/daycare_2`)
- **GOTCHA**: Do NOT run from inside frontend/ — it creates the directory
- **GOTCHA**: Template must be `react-ts` for TypeScript support
- **VALIDATE**: `ls frontend/` shows `src/`, `index.html`, `package.json`, `vite.config.ts`

### TASK 2: UPDATE frontend/vite.config.ts — Set port 3010

- **IMPLEMENT**: Replace default config with:
```ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 3010,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})
```
- **GOTCHA**: `path` alias requires `@types/node` — install with `bun add -d @types/node`
- **VALIDATE**: `cd frontend && bun dev` starts on port 3010 and fails (not auto-increments) if 3010 is taken

### TASK 3: ADD frontend dependencies — Core runtime libraries

- **IMPLEMENT**: From `frontend/` directory:
```bash
bun add react-router-dom recharts framer-motion lucide-react
bun add -d @types/node
```
- **VALIDATE**: `cat frontend/package.json` shows all 4 packages in dependencies

### TASK 4: CREATE frontend/postcss.config.js — PostCSS for Tailwind

- **IMPLEMENT**:
```js
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```
- **VALIDATE**: File exists at `frontend/postcss.config.js`

### TASK 5: ADD Tailwind CSS — Install and configure

- **IMPLEMENT**: From `frontend/`:
```bash
bun add -d tailwindcss postcss autoprefixer
bunx tailwindcss init -p
```
- **VALIDATE**: `frontend/tailwind.config.js` and `frontend/postcss.config.js` both exist

### TASK 6: UPDATE frontend/tailwind.config.js — Dark mode + content paths

- **IMPLEMENT**:
```js
/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        border: "hsl(var(--border))",
        input: "hsl(var(--input))",
        ring: "hsl(var(--ring))",
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
        },
        secondary: {
          DEFAULT: "hsl(var(--secondary))",
          foreground: "hsl(var(--secondary-foreground))",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        accent: {
          DEFAULT: "hsl(var(--accent))",
          foreground: "hsl(var(--accent-foreground))",
        },
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
    },
  },
  plugins: [],
}
```
- **VALIDATE**: Config includes `darkMode: ["class"]` and all content paths

### TASK 7: UPDATE frontend/src/index.css — Tailwind directives + CSS variables

- **IMPLEMENT**: Replace file contents with:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;
    --card: 222.2 84% 4.9%;
    --card-foreground: 210 40% 98%;
    --popover: 222.2 84% 4.9%;
    --popover-foreground: 210 40% 98%;
    --primary: 238 84% 67%;
    --primary-foreground: 222.2 47.4% 11.2%;
    --secondary: 217.2 32.6% 17.5%;
    --secondary-foreground: 210 40% 98%;
    --muted: 217.2 32.6% 17.5%;
    --muted-foreground: 215 20.2% 65.1%;
    --accent: 217.2 32.6% 17.5%;
    --accent-foreground: 210 40% 98%;
    --destructive: 0 62.8% 30.6%;
    --destructive-foreground: 210 40% 98%;
    --border: 217.2 32.6% 17.5%;
    --input: 217.2 32.6% 17.5%;
    --ring: 238 84% 67%;
    --radius: 0.5rem;
  }
}

@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
    font-family: 'Inter', sans-serif;
  }
}
```
- **NOTE**: CSS variables are hardcoded for dark slate theme (background = slate-950, primary = indigo-500)
- **VALIDATE**: File contains all `@tailwind` directives and `--background` variable

### TASK 8: CREATE frontend/components.json — Shadcn/ui config

- **IMPLEMENT**: Create file (avoids interactive prompts from `bunx shadcn init`):
```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "default",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "config": "tailwind.config.js",
    "css": "src/index.css",
    "baseColor": "slate",
    "cssVariables": true,
    "prefix": ""
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui",
    "lib": "@/lib",
    "hooks": "@/hooks"
  },
  "iconLibrary": "lucide"
}
```
- **VALIDATE**: `frontend/components.json` exists with `"baseColor": "slate"`

### TASK 9: CREATE frontend/src/lib/utils.ts — Shadcn cn() utility

- **IMPLEMENT**: Shadcn requires this utility:
```ts
import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```
- **INSTALL**: `bun add clsx tailwind-merge`
- **VALIDATE**: `frontend/src/lib/utils.ts` exists

### TASK 10: ADD Shadcn/ui components — Install all required components

- **IMPLEMENT**: From `frontend/`:
```bash
bunx shadcn@latest add card badge button table progress tabs separator alert skeleton dialog select textarea label scroll-area
```
- **GOTCHA**: Run from `frontend/` directory where `components.json` lives
- **GOTCHA**: If prompted about overwriting, select yes
- **VALIDATE**: `ls frontend/src/components/ui/` shows card.tsx, badge.tsx, button.tsx, table.tsx, etc.

### TASK 11: UPDATE frontend/src/main.tsx — React 19 entry point

- **IMPLEMENT**:
```tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```
- **VALIDATE**: File uses `createRoot` (React 19 pattern)

### TASK 12: UPDATE frontend/src/App.tsx — Placeholder app shell

- **IMPLEMENT**:
```tsx
function App() {
  return (
    <div className="min-h-screen bg-slate-900 text-white flex items-center justify-center">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-indigo-400 mb-2">ChildcareOS</h1>
        <p className="text-slate-400">Setup complete. Ready for feature implementation.</p>
      </div>
    </div>
  )
}

export default App
```
- **VALIDATE**: `cd frontend && bun dev` → browser shows ChildcareOS text on dark background at http://localhost:3010

### TASK 13: CREATE agent/ directory — Initialize uv Python project

- **IMPLEMENT**: From repo root:
```bash
mkdir -p agent/agents agent/routers
cd agent && uv init --no-readme
```
- **GOTCHA**: `uv init` creates `pyproject.toml`, `main.py` (rename/replace), `.python-version`
- **VALIDATE**: `ls agent/` shows `pyproject.toml`, `.python-version`

### TASK 14: ADD Python dependencies via uv

- **IMPLEMENT**: From `agent/`:
```bash
uv add fastapi "uvicorn[standard]" anthropic asyncpg python-dotenv pydantic
```
- **VALIDATE**: `cat agent/pyproject.toml` shows all 6 packages in `[project.dependencies]`

### TASK 15: COPY .env — Set up environment variables

- **IMPLEMENT**: From repo root:
```bash
cp ../../.env .env
```
- **GOTCHA**: The spec says env vars live at `../../.env` relative to the project root. Copy to project root (not `agent/`). Both `frontend` and `agent` will reference `../.env` or the root `.env`.
- **IMPLEMENT**: Also create `agent/.env` symlink or copy:
```bash
cp .env agent/.env
```
- **VALIDATE**: `cat agent/.env` shows `ANTHROPIC_API_KEY` and `POSTGRES_URL` (non-empty values)

### TASK 16: CREATE agent/schema.sql — All 9 table definitions

- **IMPLEMENT**: Create with all tables using `CREATE TABLE IF NOT EXISTS` pattern:
```sql
CREATE TABLE IF NOT EXISTS centers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    licensed_capacity INTEGER NOT NULL,
    state VARCHAR(2) NOT NULL,
    license_number VARCHAR(100),
    director_name VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS rooms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    center_id UUID NOT NULL REFERENCES centers(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    age_group VARCHAR(20) NOT NULL CHECK (age_group IN ('infant', 'toddler', 'preschool', 'pre_k')),
    licensed_capacity INTEGER NOT NULL,
    required_ratio_staff INTEGER NOT NULL,
    required_ratio_children INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS staff (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    center_id UUID NOT NULL REFERENCES centers(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('director', 'lead_teacher', 'assistant_teacher', 'aide', 'substitute')),
    email VARCHAR(255),
    phone VARCHAR(20),
    hire_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    is_on_call BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS certifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    cert_type VARCHAR(50) NOT NULL CHECK (cert_type IN ('cpr_first_aid', 'background_check', 'state_license', 'continuing_ed', 'food_handler')),
    issued_date DATE,
    expiry_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('current', 'expiring_soon', 'expired')),
    document_url TEXT
);

CREATE TABLE IF NOT EXISTS children (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    center_id UUID NOT NULL REFERENCES centers(id) ON DELETE CASCADE,
    room_id UUID REFERENCES rooms(id),
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    enrollment_status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (enrollment_status IN ('active', 'waitlist', 'inactive')),
    parent_name VARCHAR(255),
    parent_email VARCHAR(255),
    parent_phone VARCHAR(20),
    subsidy_type VARCHAR(20) DEFAULT 'private_pay' CHECK (subsidy_type IN ('private_pay', 'ccdf', 'vpk', 'other'))
);

CREATE TABLE IF NOT EXISTS attendance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    child_id UUID NOT NULL REFERENCES children(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    check_in_time TIMESTAMPTZ,
    check_out_time TIMESTAMPTZ,
    is_present BOOLEAN DEFAULT FALSE,
    UNIQUE(child_id, date)
);

CREATE TABLE IF NOT EXISTS staff_attendance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    staff_id UUID NOT NULL REFERENCES staff(id) ON DELETE CASCADE,
    room_id UUID NOT NULL REFERENCES rooms(id),
    date DATE NOT NULL,
    clock_in TIMESTAMPTZ,
    clock_out TIMESTAMPTZ,
    is_present BOOLEAN DEFAULT FALSE,
    UNIQUE(staff_id, date)
);

CREATE TABLE IF NOT EXISTS daily_reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    child_id UUID NOT NULL REFERENCES children(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    narrative TEXT,
    meals JSONB DEFAULT '{}',
    nap_start TIMESTAMPTZ,
    nap_end TIMESTAMPTZ,
    mood VARCHAR(20) CHECK (mood IN ('great', 'good', 'fussy', 'sick')),
    activities TEXT[],
    sent_at TIMESTAMPTZ,
    UNIQUE(child_id, date)
);

CREATE TABLE IF NOT EXISTS alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    center_id UUID NOT NULL REFERENCES centers(id) ON DELETE CASCADE,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('critical', 'warning', 'info')),
    category VARCHAR(30) NOT NULL CHECK (category IN ('compliance', 'ratio', 'enrollment', 'financial', 'communication')),
    title VARCHAR(255) NOT NULL,
    body TEXT NOT NULL,
    action_label VARCHAR(100),
    action_url TEXT,
    is_resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_rooms_center ON rooms(center_id);
CREATE INDEX IF NOT EXISTS idx_staff_center ON staff(center_id);
CREATE INDEX IF NOT EXISTS idx_certifications_staff ON certifications(staff_id);
CREATE INDEX IF NOT EXISTS idx_children_center ON children(center_id);
CREATE INDEX IF NOT EXISTS idx_children_room ON children(room_id);
CREATE INDEX IF NOT EXISTS idx_attendance_child_date ON attendance(child_id, date);
CREATE INDEX IF NOT EXISTS idx_staff_attendance_date ON staff_attendance(staff_id, date);
CREATE INDEX IF NOT EXISTS idx_daily_reports_child_date ON daily_reports(child_id, date);
CREATE INDEX IF NOT EXISTS idx_alerts_center ON alerts(center_id);
CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity);
```
- **VALIDATE**: File contains all 9 table definitions, all with `IF NOT EXISTS`

### TASK 17: CREATE agent/database.py — asyncpg connection pool + migration runner

- **IMPLEMENT**:
```python
import asyncpg
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

pool = None

async def get_pool() -> asyncpg.Pool:
    global pool
    if pool is None:
        pool = await asyncpg.create_pool(
            dsn=os.environ["POSTGRES_URL"],
            min_size=2,
            max_size=10
        )
    return pool

async def init_db():
    """Run schema migrations on startup."""
    p = await get_pool()
    schema_path = Path(__file__).parent / "schema.sql"
    schema = schema_path.read_text()
    async with p.acquire() as conn:
        await conn.execute(schema)
    print("✓ Database schema initialized")

async def close_pool():
    global pool
    if pool:
        await pool.close()
        pool = None
```
- **VALIDATE**: File imports asyncpg, defines `get_pool()`, `init_db()`, `close_pool()`

### TASK 18: CREATE agent/models.py — All Pydantic v2 models

- **IMPLEMENT**: Define all models used by API endpoints:
```python
from pydantic import BaseModel
from typing import Literal, Optional
from datetime import date, datetime
import uuid

# Enums as Literals
AgeGroup = Literal["infant", "toddler", "preschool", "pre_k"]
StaffRole = Literal["director", "lead_teacher", "assistant_teacher", "aide", "substitute"]
CertType = Literal["cpr_first_aid", "background_check", "state_license", "continuing_ed", "food_handler"]
CertStatus = Literal["current", "expiring_soon", "expired"]
EnrollmentStatus = Literal["active", "waitlist", "inactive"]
Mood = Literal["great", "good", "fussy", "sick"]
Severity = Literal["critical", "warning", "info"]
AlertCategory = Literal["compliance", "ratio", "enrollment", "financial", "communication"]
RatioStatus = Literal["in_ratio", "warning", "out_of_ratio"]

class CertificationResponse(BaseModel):
    id: str
    cert_type: CertType
    issued_date: Optional[date]
    expiry_date: date
    status: CertStatus
    days_until_expiry: int

class StaffWithCerts(BaseModel):
    id: str
    name: str
    role: StaffRole
    email: Optional[str]
    phone: Optional[str]
    is_active: bool
    is_on_call: bool
    certifications: list[CertificationResponse]

class RoomStatusResponse(BaseModel):
    room_id: str
    name: str
    age_group: AgeGroup
    children_present: int
    staff_present: int
    required_ratio_staff: int
    required_ratio_children: int
    status: RatioStatus
    licensed_capacity: int

class AlertResponse(BaseModel):
    id: str
    severity: Severity
    category: AlertCategory
    title: str
    body: str
    action_label: Optional[str]
    action_url: Optional[str]
    is_resolved: bool
    created_at: datetime
    resolved_at: Optional[datetime]

class AlertsSummary(BaseModel):
    critical: int
    warning: int
    info: int

class EnrollmentSummary(BaseModel):
    enrolled: int
    licensed_capacity: int
    occupancy_pct: float

class StaffStatus(BaseModel):
    scheduled_today: int
    checked_in: int
    needed_for_current_enrollment: int

class DashboardResponse(BaseModel):
    health_score: int
    enrollment: EnrollmentSummary
    alerts_summary: AlertsSummary
    staff_status: StaffStatus
    top_alerts: list[AlertResponse]
    director_name: str

class ReportStatus(BaseModel):
    child_id: str
    name: str
    room_name: str
    report_status: Literal["generated", "pending", "sent"]
    narrative: Optional[str]
    sent_at: Optional[datetime]
    mood: Optional[Mood]

class SubstituteOption(BaseModel):
    id: str
    name: str
    phone: Optional[str]
    is_on_call: bool

class CalloutResponse(BaseModel):
    substitute_options: list[SubstituteOption]
    draft_message: str

class GenerateReportsRequest(BaseModel):
    child_ids: list[str] | Literal["all"]

class CalloutRequest(BaseModel):
    staff_id: str
    date: str
```
- **VALIDATE**: File defines all models without import errors: `cd agent && uv run python -c "from models import DashboardResponse; print('OK')"`

### TASK 19: CREATE agent/main.py — FastAPI app with CORS and startup

- **IMPLEMENT**:
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from database import init_db, close_pool, get_pool
from seed import seed_database

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    pool = await get_pool()
    async with pool.acquire() as conn:
        count = await conn.fetchval("SELECT COUNT(*) FROM centers")
        if count == 0:
            print("No data found — seeding demo center...")
            await seed_database(conn)
    yield
    # Shutdown
    await close_pool()

app = FastAPI(title="ChildcareOS API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3010"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/api/seed")
async def reseed():
    from seed import seed_database
    pool = await get_pool()
    async with pool.acquire() as conn:
        # Clear existing data
        await conn.execute("DELETE FROM centers")
        await seed_database(conn)
    return {"seeded": True, "message": "Sunshine Learning Center created"}
```
- **GOTCHA**: Use `lifespan` context manager (not deprecated `@app.on_event("startup")`)
- **VALIDATE**: `cd agent && uv run uvicorn main:app --port 8000 --reload` starts without errors

### TASK 20: CREATE agent/seed.py — Sunshine Learning Center demo data

- **IMPLEMENT**: Full seeder with all demo scenarios. Key data to create:

**Center:**
```python
center_id = await conn.fetchval("""
    INSERT INTO centers (name, licensed_capacity, state, license_number, director_name)
    VALUES ('Sunshine Learning Center', 52, 'FL', 'FL-2024-12345', 'Sarah Mitchell')
    RETURNING id
""")
```

**Rooms (4 rooms):**
- Infant Room A: capacity=8, ratio 1 staff per 4 children
- Toddler Room B: capacity=12, ratio 1 staff per 6 children
- Preschool 1: capacity=16, ratio 1 staff per 11 children
- Pre-K 2: capacity=16, ratio 1 staff per 12 children

**Staff (9 members) with demo cert scenarios:**
- Maria Rodriguez (lead_teacher) — CPR expires in 23 days from TODAY → `status='expiring_soon'`
- James Thompson (assistant_teacher) — continuing_ed EXPIRED 45 days ago → `status='expired'`
- Lisa Kim (lead_teacher) — state_license expires in 45 days → `status='expiring_soon'`
- 6 other staff members with all-current certs

**Children (42 active + 10 waitlisted):**
- 8 in Infant Room A, 11 in Toddler Room B, 14 in Preschool 1, 9 in Pre-K 2
- 10 waitlisted children (room_id=NULL)
- Include Thompson family child with `parent_name='David Thompson'`

**Today's attendance:**
- All 42 active children marked present (check_in set, check_out NULL)
- For Toddler Room B: 2 staff clocked in (ratio: 11 children / 2 staff → warning status)
- Infant Room A: 1 staff clocked in (4 children / 1 staff → in_ratio)

**14 days of historical attendance and daily_reports** with sample narratives.

**Pre-loaded alerts (demo scenarios):**
```python
alerts = [
    {
        "severity": "warning",
        "category": "compliance",
        "title": "CPR/First Aid Expiring Soon — Maria Rodriguez",
        "body": "Maria Rodriguez's CPR/First Aid certification expires in 23 days (on {expiry_date}). Florida requires all lead teachers to maintain current CPR certification.",
        "action_label": "Send Reminder",
    },
    {
        "severity": "critical",
        "category": "compliance",
        "title": "Continuing Education EXPIRED — James Thompson",
        "body": "James Thompson's continuing education certification expired 45 days ago. This must be resolved before the next state inspection.",
        "action_label": "View Details",
    },
    {
        "severity": "warning",
        "category": "ratio",
        "title": "Toddler Room B — One Call-Out From Ratio Violation",
        "body": "Toddler Room B currently has 11 children and 2 staff (ratio: 1:5.5, required: 1:6). If one staff member calls out, the room will be out of compliance.",
        "action_label": "View Room",
    },
    {
        "severity": "info",
        "category": "enrollment",
        "title": "Re-Enrollment Reminder — Thompson Family",
        "body": "The Thompson family (Emma Thompson, Preschool 1) has not re-enrolled for the upcoming semester. Deadline is in 14 days.",
        "action_label": "Contact Family",
    },
    {
        "severity": "warning",
        "category": "financial",
        "title": "Enrollment Below Break-Even Threshold",
        "body": "Current enrollment is 42/52 (81%). Your estimated break-even occupancy is 85% (44 children). Consider outreach to waitlisted families.",
        "action_label": "View Waitlist",
    },
]
```
- **GOTCHA**: Use `datetime.now(timezone.utc)` and `date.today()` for date calculations, not hardcoded dates
- **GOTCHA**: Maria's expiry = `date.today() + timedelta(days=23)`, James's expiry = `date.today() - timedelta(days=45)`
- **VALIDATE**: After server start, `curl http://localhost:8000/api/seed` → `{"seeded": true, ...}`

### TASK 21: CREATE agent/agents/__init__.py and agent/routers/__init__.py — Package markers

- **IMPLEMENT**: Create empty `__init__.py` files in both directories:
```bash
touch agent/agents/__init__.py agent/routers/__init__.py
```
- **VALIDATE**: Both files exist

### TASK 22: FINAL VALIDATION — End-to-end startup test

- **IMPLEMENT**: Run both servers and verify
- **VALIDATE**:
```bash
# Terminal 1: Start backend
cd agent && uv run uvicorn main:app --port 8000 --reload
# Expected output: "✓ Database schema initialized", "No data found — seeding demo center..." (first run), "Application startup complete"

# Terminal 2: Verify backend
curl http://localhost:8000/health
# Expected: {"status":"ok"}

# Terminal 3: Start frontend
cd frontend && bun dev
# Expected: "VITE v5.x.x ready in Xms", "Local: http://localhost:3010/"

# Browser: Open http://localhost:3010
# Expected: Dark slate background with "ChildcareOS" in indigo
```

---

## TESTING STRATEGY

### Unit Tests
Not applicable for this setup phase — validation is done via server startup and curl commands.

### Integration Tests
- `GET /health` returns `{"status": "ok"}`
- Database schema creates all 9 tables (verify via psql or Neon console)
- `POST /api/seed` completes without error and returns `{"seeded": true}`
- Frontend loads at http://localhost:3010 with dark background

### Edge Cases
- If `POSTGRES_URL` is missing from .env, backend should fail fast with a clear error (not silently)
- If port 3010 is already in use, Vite should exit with error (not silently increment to 3011)
- Seeder should be idempotent: `DELETE FROM centers` cascade-deletes all child records before re-seeding

---

## VALIDATION COMMANDS

### Level 1: File Existence

```bash
# Verify frontend scaffold
ls frontend/src/components/ui/  # Should show card.tsx, badge.tsx, button.tsx, etc.
ls frontend/src/lib/utils.ts    # Should exist
cat frontend/vite.config.ts | grep "3010"  # Should find port

# Verify backend scaffold
ls agent/pyproject.toml agent/main.py agent/database.py agent/models.py agent/seed.py agent/schema.sql
ls agent/agents/__init__.py agent/routers/__init__.py
cat agent/.env | grep "POSTGRES_URL"  # Should find non-empty value
```

### Level 2: Python Import Check

```bash
cd agent && uv run python -c "from models import DashboardResponse, AlertResponse; print('Models OK')"
cd agent && uv run python -c "from database import get_pool, init_db; print('Database OK')"
cd agent && uv run python -c "from main import app; print('App OK')"
```

### Level 3: Backend Server

```bash
# In background terminal, start backend:
cd agent && uv run uvicorn main:app --port 8000

# Verify health
curl -s http://localhost:8000/health | python3 -m json.tool
# Expected: {"status": "ok"}

# Verify seed endpoint
curl -s -X POST http://localhost:8000/api/seed | python3 -m json.tool
# Expected: {"seeded": true, "message": "Sunshine Learning Center created"}
```

### Level 4: Frontend Build Check

```bash
cd frontend && bun run build
# Expected: No TypeScript errors, build succeeds
```

### Level 5: Database Verification (via Neon MCP or psql)

```sql
-- Verify all 9 tables exist
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
-- Expected: alerts, attendance, certifications, children, centers, daily_reports, rooms, staff, staff_attendance

-- Verify seed data
SELECT name, licensed_capacity, state FROM centers;
-- Expected: Sunshine Learning Center, 52, FL

SELECT COUNT(*) FROM children WHERE enrollment_status = 'active';
-- Expected: 42

SELECT COUNT(*) FROM alerts WHERE is_resolved = false;
-- Expected: 5

SELECT name, expiry_date FROM certifications
JOIN staff ON certifications.staff_id = staff.id
WHERE certifications.status IN ('expiring_soon', 'expired')
ORDER BY expiry_date;
-- Expected: James Thompson expired cert, Maria Rodriguez expiring cert
```

---

## ACCEPTANCE CRITERIA

- [ ] `frontend/` directory exists with full Vite + React 19 + TypeScript scaffold
- [ ] Frontend runs on port 3010 with `bun dev` — dark slate background visible in browser
- [ ] Tailwind CSS dark theme configured with slate-900 background, indigo primary
- [ ] Shadcn/ui components installed: card, badge, button, table, progress, tabs, separator, alert, skeleton
- [ ] `agent/` directory exists with FastAPI + uv project
- [ ] Backend starts on port 8000 with `uv run uvicorn main:app --port 8000`
- [ ] `GET /health` returns `{"status": "ok"}`
- [ ] All 9 PostgreSQL tables created via `schema.sql`
- [ ] Demo data seeded: Sunshine Learning Center with 42 active children, 9 staff, 5 pre-loaded alerts
- [ ] Maria's CPR cert expiry is 23 days from today (not hardcoded date)
- [ ] James's continuing_ed is marked expired
- [ ] Auto-seed runs on first startup when centers table is empty
- [ ] `POST /api/seed` resets and re-seeds data
- [ ] No console errors in browser at http://localhost:3010
- [ ] `bun run build` in frontend/ succeeds with no TypeScript errors
- [ ] Python import check passes for models.py, database.py, main.py

---

## COMPLETION CHECKLIST

- [ ] All 22 tasks completed in order
- [ ] Each task validation passed before moving to next
- [ ] Both servers running simultaneously without conflicts
- [ ] Frontend visible in browser on port 3010
- [ ] Backend health check passing on port 8000
- [ ] All 9 database tables exist
- [ ] All 5 demo alert scenarios loaded
- [ ] No linting or type checking errors
- [ ] Build succeeds for production

---

## NOTES

**Why not Next.js?** The spec explicitly requires React + Vite (not Next.js). The existing Next.js project at repo root is a different product (link-in-bio builder). ChildcareOS is built alongside it in subdirectories.

**Port 3000 is TAKEN** — the existing Next.js app runs on port 3000. Vite must use 3010 with `strictPort: true`.

**uv vs pip** — The spec requires `uv` as the Python package manager. Never use `pip install` or `python -m venv` directly; use `uv add` and `uv run`.

**Bun vs npm/yarn** — Frontend uses Bun as both the runtime and package manager. Use `bun` not `npm` or `yarn` for all frontend commands.

**No Drizzle for Python backend** — The spec uses asyncpg (raw SQL) for the Python backend, NOT an ORM like SQLAlchemy or Tortoise. Migrations are run by executing schema.sql on startup.

**Date calculations in seed.py** — All relative dates (Maria: 23 days, James: -45 days) must use `datetime.today() + timedelta(days=N)` to remain accurate over time, never hardcoded dates.

**Health score formula:**
```
health_score = (no_critical_alerts ? 40 : 0) + (occupancy_pct / 100 * 30) + (all_ratios_ok ? 30 : 0)
```
With demo data: no criticals=FALSE (James expired=critical), occupancy=81% → `0 + (0.81*30) + 30 = 0 + 24.3 + 30 = 54.3`...

Wait — re-read the spec: "Confirm health score calculation produces 87/100 with demo data (Maria warning = not critical, ratio watch = not violation)". The pre-loaded "critical" for James is a compliance alert but may not count against the health score formula (which checks for critical *ratio* or *operational* issues vs compliance audit alerts). Interpret: `critical_alert_exists` in the formula means unresolved critical alerts in the `alerts` table → James's critical WOULD drop it. The spec's 87 target may require James's critical to be pre-resolved or the formula to exclude compliance category. **Flag this as a known discrepancy** — implement the formula as specified and verify the actual score; adjust if needed during the dashboard feature phase.

**Confidence Score: 8/10** — All patterns are explicit in the spec, tech stack is well-documented, and the main risks are date-relative seed data and the health score discrepancy noted above.
