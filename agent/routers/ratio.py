from fastapi import APIRouter
from database import get_pool
from models import RoomStatusResponse, SubstituteOption, CalloutResponse, CalloutRequest
from datetime import date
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

            # Compute status: ceil(children / ratio_children) = staff needed
            if children_present == 0:
                status = 'in_ratio'
            else:
                staff_needed = math.ceil(children_present / r['required_ratio_children'])
                if staff_present < staff_needed:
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

        # Get calling-out staff name
        staff_row = await conn.fetchrow(
            "SELECT name FROM staff WHERE id=$1",
            req.staff_id
        )
        staff_name = staff_row['name'] if staff_row else "Staff member"

        # Get their room name
        room_row = await conn.fetchrow(
            """SELECT r.name FROM staff_attendance sa
               JOIN rooms r ON sa.room_id = r.id
               WHERE sa.staff_id=$1 AND sa.date=$2""",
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
