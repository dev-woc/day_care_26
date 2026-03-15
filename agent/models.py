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
