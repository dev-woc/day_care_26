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
  getDashboard: () => apiFetch<DashboardData>('/api/dashboard'),
  getComplianceStaff: () => apiFetch<StaffWithCerts[]>('/api/compliance/staff'),
  getComplianceReport: () => apiFetch<string>('/api/compliance/report'),
  getRatioStatus: () => apiFetch<RoomStatus[]>('/api/ratio/current'),
  reportCallout: (staff_id: string, date: string) =>
    apiFetch<CalloutResult>('/api/ratio/callout', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ staff_id, date }),
    }),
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
}
