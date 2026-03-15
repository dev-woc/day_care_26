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
        params: list = [resolved]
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
