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
