from fastapi import APIRouter
from database import get_pool
from models import DashboardResponse, EnrollmentSummary, AlertsSummary, StaffStatus, AlertResponse
from datetime import date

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
        director_name = center['director_name'].split()[0]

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
