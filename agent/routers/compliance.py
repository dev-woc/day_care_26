from fastapi import APIRouter
from fastapi.responses import StreamingResponse, PlainTextResponse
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
            return PlainTextResponse(content="No center data found.", media_type="text/plain")

        center_id_row = await conn.fetchrow("SELECT id FROM centers LIMIT 1")
        center_id = center_id_row['id']

        staff_rows = await conn.fetch(
            """SELECT id, name, role FROM staff
               WHERE center_id=$1 AND is_active=TRUE ORDER BY name""",
            center_id
        )

        lines = [
            "# Pre-Inspection Compliance Report",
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
    return PlainTextResponse(content=report_text, media_type="text/plain")
