from datetime import date, datetime, timedelta, timezone
import asyncpg


async def seed_database(conn: asyncpg.Connection):
    """Seed Sunshine Learning Center demo data."""
    today = date.today()
    now = datetime.now(timezone.utc)

    # ── Center ──────────────────────────────────────────────────────────────
    center_id = await conn.fetchval("""
        INSERT INTO centers (name, licensed_capacity, state, license_number, director_name)
        VALUES ('Sunshine Learning Center', 52, 'FL', 'FL-2024-12345', 'Sarah Mitchell')
        RETURNING id
    """)

    # ── Rooms ────────────────────────────────────────────────────────────────
    infant_room_id = await conn.fetchval("""
        INSERT INTO rooms (center_id, name, age_group, licensed_capacity, required_ratio_staff, required_ratio_children)
        VALUES ($1, 'Infant Room A', 'infant', 8, 1, 4)
        RETURNING id
    """, center_id)

    toddler_room_id = await conn.fetchval("""
        INSERT INTO rooms (center_id, name, age_group, licensed_capacity, required_ratio_staff, required_ratio_children)
        VALUES ($1, 'Toddler Room B', 'toddler', 12, 1, 6)
        RETURNING id
    """, center_id)

    preschool_room_id = await conn.fetchval("""
        INSERT INTO rooms (center_id, name, age_group, licensed_capacity, required_ratio_staff, required_ratio_children)
        VALUES ($1, 'Preschool 1', 'preschool', 16, 1, 11)
        RETURNING id
    """, center_id)

    prek_room_id = await conn.fetchval("""
        INSERT INTO rooms (center_id, name, age_group, licensed_capacity, required_ratio_staff, required_ratio_children)
        VALUES ($1, 'Pre-K 2', 'pre_k', 16, 1, 12)
        RETURNING id
    """, center_id)

    # ── Staff ────────────────────────────────────────────────────────────────
    # Sarah Mitchell - director
    sarah_id = await conn.fetchval("""
        INSERT INTO staff (center_id, name, role, email, phone, hire_date, is_active, is_on_call)
        VALUES ($1, 'Sarah Mitchell', 'director', 'sarah@sunshinelearning.com', '407-555-0101', '2019-08-01', TRUE, FALSE)
        RETURNING id
    """, center_id)

    # Maria Rodriguez - lead teacher (CPR expiring in 23 days)
    maria_id = await conn.fetchval("""
        INSERT INTO staff (center_id, name, role, email, phone, hire_date, is_active, is_on_call)
        VALUES ($1, 'Maria Rodriguez', 'lead_teacher', 'maria@sunshinelearning.com', '407-555-0102', '2021-03-15', TRUE, FALSE)
        RETURNING id
    """, center_id)

    # James Thompson - assistant teacher (continuing_ed EXPIRED 45 days ago)
    james_id = await conn.fetchval("""
        INSERT INTO staff (center_id, name, role, email, phone, hire_date, is_active, is_on_call)
        VALUES ($1, 'James Thompson', 'assistant_teacher', 'james@sunshinelearning.com', '407-555-0103', '2022-06-01', TRUE, FALSE)
        RETURNING id
    """, center_id)

    # Lisa Kim - lead teacher (state_license expiring in 45 days)
    lisa_id = await conn.fetchval("""
        INSERT INTO staff (center_id, name, role, email, phone, hire_date, is_active, is_on_call)
        VALUES ($1, 'Lisa Kim', 'lead_teacher', 'lisa@sunshinelearning.com', '407-555-0104', '2020-09-01', TRUE, FALSE)
        RETURNING id
    """, center_id)

    # Additional staff with current certs
    staff_ids = []
    additional_staff = [
        ('Carlos Rivera', 'assistant_teacher', 'carlos@sunshinelearning.com', '407-555-0105'),
        ('Jennifer Walsh', 'lead_teacher', 'jennifer@sunshinelearning.com', '407-555-0106'),
        ('Marcus Johnson', 'aide', 'marcus@sunshinelearning.com', '407-555-0107'),
        ('Priya Patel', 'lead_teacher', 'priya@sunshinelearning.com', '407-555-0108'),
        ('Tom Baker', 'substitute', 'tom@sunshinelearning.com', '407-555-0109'),
    ]
    for name, role, email, phone in additional_staff:
        is_on_call = (role == 'substitute')
        sid = await conn.fetchval("""
            INSERT INTO staff (center_id, name, role, email, phone, hire_date, is_active, is_on_call)
            VALUES ($1, $2, $3, $4, $5, '2021-01-01', TRUE, $6)
            RETURNING id
        """, center_id, name, role, email, phone, is_on_call)
        staff_ids.append(sid)

    carlos_id, jennifer_id, marcus_id, priya_id, tom_id = staff_ids

    # ── Certifications ───────────────────────────────────────────────────────
    # Sarah - all current
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'cpr_first_aid', $2, $3, 'current')
    """, sarah_id, today - timedelta(days=180), today + timedelta(days=545))
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'state_license', $2, $3, 'current')
    """, sarah_id, today - timedelta(days=365), today + timedelta(days=365))
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'background_check', $2, $3, 'current')
    """, sarah_id, today - timedelta(days=90), today + timedelta(days=640))

    # Maria - CPR expiring in 23 days
    maria_cpr_expiry = today + timedelta(days=23)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'cpr_first_aid', $2, $3, 'expiring_soon')
    """, maria_id, today - timedelta(days=702), maria_cpr_expiry)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'state_license', $2, $3, 'current')
    """, maria_id, today - timedelta(days=200), today + timedelta(days=530))
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'background_check', $2, $3, 'current')
    """, maria_id, today - timedelta(days=120), today + timedelta(days=610))

    # James - continuing_ed EXPIRED 45 days ago
    james_expired = today - timedelta(days=45)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'continuing_ed', $2, $3, 'expired')
    """, james_id, today - timedelta(days=410), james_expired)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'cpr_first_aid', $2, $3, 'current')
    """, james_id, today - timedelta(days=100), today + timedelta(days=625))
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'background_check', $2, $3, 'current')
    """, james_id, today - timedelta(days=60), today + timedelta(days=665))

    # Lisa - state_license expiring in 45 days
    lisa_expiry = today + timedelta(days=45)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'state_license', $2, $3, 'expiring_soon')
    """, lisa_id, today - timedelta(days=685), lisa_expiry)
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'cpr_first_aid', $2, $3, 'current')
    """, lisa_id, today - timedelta(days=50), today + timedelta(days=675))
    await conn.execute("""
        INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
        VALUES ($1, 'background_check', $2, $3, 'current')
    """, lisa_id, today - timedelta(days=80), today + timedelta(days=645))

    # All other staff - current certs
    for sid in [carlos_id, jennifer_id, marcus_id, priya_id, tom_id]:
        await conn.execute("""
            INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
            VALUES ($1, 'cpr_first_aid', $2, $3, 'current')
        """, sid, today - timedelta(days=90), today + timedelta(days=635))
        await conn.execute("""
            INSERT INTO certifications (staff_id, cert_type, issued_date, expiry_date, status)
            VALUES ($1, 'background_check', $2, $3, 'current')
        """, sid, today - timedelta(days=60), today + timedelta(days=665))

    # ── Children ─────────────────────────────────────────────────────────────
    # Infant Room A: 8 children
    infant_children = [
        ('Lily', 'Anderson', '2025-04-10', 'Tom Anderson', 'tom.anderson@email.com', '407-555-1001', 'private_pay'),
        ('Noah', 'Brown', '2025-05-22', 'Sarah Brown', 'sarah.brown@email.com', '407-555-1002', 'ccdf'),
        ('Emma', 'Davis', '2025-03-15', 'Mike Davis', 'mike.davis@email.com', '407-555-1003', 'private_pay'),
        ('Liam', 'Garcia', '2025-06-01', 'Ana Garcia', 'ana.garcia@email.com', '407-555-1004', 'ccdf'),
        ('Ava', 'Harris', '2025-04-28', 'Chris Harris', 'chris.harris@email.com', '407-555-1005', 'private_pay'),
        ('Oliver', 'Jackson', '2025-05-10', 'Diane Jackson', 'diane.jackson@email.com', '407-555-1006', 'private_pay'),
        ('Mia', 'Lee', '2025-07-03', 'Kevin Lee', 'kevin.lee@email.com', '407-555-1007', 'private_pay'),
        ('Ethan', 'Martinez', '2025-06-18', 'Rosa Martinez', 'rosa.martinez@email.com', '407-555-1008', 'ccdf'),
    ]

    infant_child_ids = []
    for first, last, dob, parent_name, parent_email, parent_phone, subsidy in infant_children:
        cid = await conn.fetchval("""
            INSERT INTO children (center_id, room_id, first_name, last_name, date_of_birth, enrollment_status, parent_name, parent_email, parent_phone, subsidy_type)
            VALUES ($1, $2, $3, $4, $5, 'active', $6, $7, $8, $9)
            RETURNING id
        """, center_id, infant_room_id, first, last, date.fromisoformat(dob), parent_name, parent_email, parent_phone, subsidy)
        infant_child_ids.append(cid)

    # Toddler Room B: 11 children
    toddler_children = [
        ('Sophia', 'Miller', '2023-08-14', 'Janet Miller', 'janet.miller@email.com', '407-555-1101', 'private_pay'),
        ('James', 'Wilson', '2023-11-20', 'Robert Wilson', 'robert.wilson@email.com', '407-555-1102', 'vpk'),
        ('Charlotte', 'Moore', '2023-09-05', 'Lisa Moore', 'lisa.moore@email.com', '407-555-1103', 'private_pay'),
        ('Benjamin', 'Taylor', '2024-01-12', 'Mark Taylor', 'mark.taylor@email.com', '407-555-1104', 'ccdf'),
        ('Amelia', 'Thomas', '2023-10-30', 'Patricia Thomas', 'patricia.thomas@email.com', '407-555-1105', 'private_pay'),
        ('Lucas', 'Jackson', '2023-12-07', 'Angela Jackson', 'angela.jackson@email.com', '407-555-1106', 'private_pay'),
        ('Isabella', 'White', '2024-02-18', 'Steven White', 'steven.white@email.com', '407-555-1107', 'private_pay'),
        ('Mason', 'Harris', '2023-07-25', 'Karen Harris', 'karen.harris@email.com', '407-555-1108', 'ccdf'),
        ('Evelyn', 'Clark', '2024-01-02', 'David Clark', 'david.clark@email.com', '407-555-1109', 'private_pay'),
        ('Henry', 'Lewis', '2023-09-19', 'Sandra Lewis', 'sandra.lewis@email.com', '407-555-1110', 'vpk'),
        ('Grace', 'Robinson', '2023-11-11', 'Paul Robinson', 'paul.robinson@email.com', '407-555-1111', 'private_pay'),
    ]

    toddler_child_ids = []
    for first, last, dob, parent_name, parent_email, parent_phone, subsidy in toddler_children:
        cid = await conn.fetchval("""
            INSERT INTO children (center_id, room_id, first_name, last_name, date_of_birth, enrollment_status, parent_name, parent_email, parent_phone, subsidy_type)
            VALUES ($1, $2, $3, $4, $5, 'active', $6, $7, $8, $9)
            RETURNING id
        """, center_id, toddler_room_id, first, last, date.fromisoformat(dob), parent_name, parent_email, parent_phone, subsidy)
        toddler_child_ids.append(cid)

    # Preschool 1: 14 children (includes Thompson family child)
    preschool_children = [
        ('Emma', 'Thompson', '2022-04-22', 'David Thompson', 'david.thompson@email.com', '407-555-1201', 'private_pay'),
        ('Logan', 'Walker', '2022-07-14', 'Michelle Walker', 'michelle.walker@email.com', '407-555-1202', 'private_pay'),
        ('Chloe', 'Hall', '2022-05-03', 'Richard Hall', 'richard.hall@email.com', '407-555-1203', 'vpk'),
        ('Jack', 'Allen', '2022-08-19', 'Jennifer Allen', 'jennifer.allen@email.com', '407-555-1204', 'private_pay'),
        ('Penelope', 'Young', '2022-06-11', 'Thomas Young', 'thomas.young@email.com', '407-555-1205', 'ccdf'),
        ('Aiden', 'King', '2022-09-07', 'Barbara King', 'barbara.king@email.com', '407-555-1206', 'private_pay'),
        ('Riley', 'Wright', '2022-03-28', 'Joseph Wright', 'joseph.wright@email.com', '407-555-1207', 'private_pay'),
        ('Zoe', 'Scott', '2022-10-15', 'Dorothy Scott', 'dorothy.scott@email.com', '407-555-1208', 'vpk'),
        ('Carter', 'Green', '2022-05-22', 'Nancy Green', 'nancy.green@email.com', '407-555-1209', 'private_pay'),
        ('Nora', 'Baker', '2022-07-30', 'George Baker', 'george.baker@email.com', '407-555-1210', 'ccdf'),
        ('Owen', 'Adams', '2022-04-05', 'Laura Adams', 'laura.adams@email.com', '407-555-1211', 'private_pay'),
        ('Lillian', 'Nelson', '2022-11-18', 'Daniel Nelson', 'daniel.nelson@email.com', '407-555-1212', 'private_pay'),
        ('Samuel', 'Carter', '2022-06-24', 'Helen Carter', 'helen.carter@email.com', '407-555-1213', 'vpk'),
        ('Hannah', 'Mitchell', '2022-08-09', 'Steven Mitchell', 'steven.mitchell@email.com', '407-555-1214', 'private_pay'),
    ]

    preschool_child_ids = []
    for first, last, dob, parent_name, parent_email, parent_phone, subsidy in preschool_children:
        cid = await conn.fetchval("""
            INSERT INTO children (center_id, room_id, first_name, last_name, date_of_birth, enrollment_status, parent_name, parent_email, parent_phone, subsidy_type)
            VALUES ($1, $2, $3, $4, $5, 'active', $6, $7, $8, $9)
            RETURNING id
        """, center_id, preschool_room_id, first, last, date.fromisoformat(dob), parent_name, parent_email, parent_phone, subsidy)
        preschool_child_ids.append(cid)

    # Pre-K 2: 9 children
    prek_children = [
        ('Elijah', 'Perez', '2021-04-18', 'Maria Perez', 'maria.perez@email.com', '407-555-1301', 'private_pay'),
        ('Victoria', 'Roberts', '2021-06-29', 'James Roberts', 'james.roberts@email.com', '407-555-1302', 'vpk'),
        ('Jayden', 'Turner', '2021-05-11', 'Sharon Turner', 'sharon.turner@email.com', '407-555-1303', 'private_pay'),
        ('Aubrey', 'Phillips', '2021-08-04', 'Charles Phillips', 'charles.phillips@email.com', '407-555-1304', 'ccdf'),
        ('Dylan', 'Campbell', '2021-03-22', 'Christine Campbell', 'christine.campbell@email.com', '407-555-1305', 'private_pay'),
        ('Sofia', 'Parker', '2021-07-17', 'Edward Parker', 'edward.parker@email.com', '407-555-1306', 'vpk'),
        ('Gabriel', 'Evans', '2021-09-02', 'Linda Evans', 'linda.evans@email.com', '407-555-1307', 'private_pay'),
        ('Stella', 'Edwards', '2021-05-28', 'Mark Edwards', 'mark.edwards@email.com', '407-555-1308', 'private_pay'),
        ('Leo', 'Collins', '2021-06-13', 'Patricia Collins', 'patricia.collins@email.com', '407-555-1309', 'ccdf'),
    ]

    prek_child_ids = []
    for first, last, dob, parent_name, parent_email, parent_phone, subsidy in prek_children:
        cid = await conn.fetchval("""
            INSERT INTO children (center_id, room_id, first_name, last_name, date_of_birth, enrollment_status, parent_name, parent_email, parent_phone, subsidy_type)
            VALUES ($1, $2, $3, $4, $5, 'active', $6, $7, $8, $9)
            RETURNING id
        """, center_id, prek_room_id, first, last, date.fromisoformat(dob), parent_name, parent_email, parent_phone, subsidy)
        prek_child_ids.append(cid)

    # 10 waitlisted children
    waitlisted = [
        ('Mason', 'Foster', '2025-02-10', 'infant', 'Amy Foster', 'amy.foster@email.com', '407-555-1401'),
        ('Harper', 'Simmons', '2025-01-15', 'infant', 'Bruce Simmons', 'bruce.simmons@email.com', '407-555-1402'),
        ('Ellie', 'Howard', '2023-11-08', 'toddler', 'Carol Howard', 'carol.howard@email.com', '407-555-1403'),
        ('Axel', 'Ward', '2024-01-22', 'toddler', 'Dennis Ward', 'dennis.ward@email.com', '407-555-1404'),
        ('Paisley', 'Torres', '2023-08-30', 'toddler', 'Elena Torres', 'elena.torres@email.com', '407-555-1405'),
        ('Finn', 'Morgan', '2022-06-17', 'preschool', 'Frank Morgan', 'frank.morgan@email.com', '407-555-1406'),
        ('Skylar', 'Cooper', '2022-09-04', 'preschool', 'Gloria Cooper', 'gloria.cooper@email.com', '407-555-1407'),
        ('Zara', 'Reed', '2022-04-29', 'preschool', 'Henry Reed', 'henry.reed@email.com', '407-555-1408'),
        ('Miles', 'Cox', '2021-08-12', 'pre_k', 'Irene Cox', 'irene.cox@email.com', '407-555-1409'),
        ('Luna', 'Wood', '2021-05-24', 'pre_k', 'Jack Wood', 'jack.wood@email.com', '407-555-1410'),
    ]

    for first, last, dob, _, parent_name, parent_email, parent_phone in waitlisted:
        await conn.execute("""
            INSERT INTO children (center_id, room_id, first_name, last_name, date_of_birth, enrollment_status, parent_name, parent_email, parent_phone, subsidy_type)
            VALUES ($1, NULL, $2, $3, $4, 'waitlist', $5, $6, $7, 'private_pay')
        """, center_id, first, last, date.fromisoformat(dob), parent_name, parent_email, parent_phone)

    # ── Today's Attendance ────────────────────────────────────────────────────
    all_active_children = infant_child_ids + toddler_child_ids + preschool_child_ids + prek_child_ids

    check_in_time = now.replace(hour=7, minute=30, second=0, microsecond=0)

    for cid in all_active_children:
        await conn.execute("""
            INSERT INTO attendance (child_id, date, check_in_time, is_present)
            VALUES ($1, $2, $3, TRUE)
            ON CONFLICT (child_id, date) DO NOTHING
        """, cid, today, check_in_time)

    # Staff attendance today
    # Infant Room A: 1 staff (Carlos) - in_ratio for 8 children / 1:4 ratio = 2 needed (actually at limit)
    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, carlos_id, infant_room_id, today, check_in_time)

    # Toddler Room B: 2 staff (Maria + James) - 11 children / 2 staff = 1:5.5 (warning: need 1:6)
    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, maria_id, toddler_room_id, today, check_in_time)

    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, james_id, toddler_room_id, today, check_in_time)

    # Preschool 1: Jennifer + Marcus
    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, jennifer_id, preschool_room_id, today, check_in_time)

    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, marcus_id, preschool_room_id, today, check_in_time)

    # Pre-K 2: Priya + Lisa
    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, priya_id, prek_room_id, today, check_in_time)

    await conn.execute("""
        INSERT INTO staff_attendance (staff_id, room_id, date, clock_in, is_present)
        VALUES ($1, $2, $3, $4, TRUE)
        ON CONFLICT (staff_id, date) DO NOTHING
    """, lisa_id, prek_room_id, today, check_in_time)

    # ── Historical attendance (14 days back) ─────────────────────────────────
    narratives = [
        "Had a wonderful day full of exploration and discovery!",
        "Enjoyed circle time and sang songs about animals.",
        "Participated in sensory play with water and sand.",
        "Did a great job during art time with finger painting.",
        "Loved storytime and asked great questions.",
        "Played well with friends during outdoor time.",
        "Had fun building with blocks in the construction center.",
        "Tried new foods at snack time and enjoyed them.",
        "Danced and moved to music during movement class.",
        "Listened attentively during our science lesson about plants.",
        "Showed kindness to a friend who was upset today.",
        "Made a beautiful collage during art exploration.",
        "Practiced counting and sorting during math centers.",
        "Had a calm and restful nap period.",
    ]

    moods = ['great', 'great', 'good', 'great', 'good', 'great', 'good', 'great',
             'good', 'great', 'great', 'good', 'great', 'good']

    for days_back in range(1, 15):
        hist_date = today - timedelta(days=days_back)
        # Skip weekends
        if hist_date.weekday() >= 5:
            continue

        narrative = narratives[days_back - 1]
        mood = moods[days_back - 1]
        hist_checkin = datetime(hist_date.year, hist_date.month, hist_date.day, 7, 30, 0, tzinfo=timezone.utc)
        hist_checkout = datetime(hist_date.year, hist_date.month, hist_date.day, 17, 30, 0, tzinfo=timezone.utc)
        nap_start = datetime(hist_date.year, hist_date.month, hist_date.day, 12, 30, 0, tzinfo=timezone.utc)
        nap_end = datetime(hist_date.year, hist_date.month, hist_date.day, 14, 0, 0, tzinfo=timezone.utc)

        for cid in all_active_children:
            await conn.execute("""
                INSERT INTO attendance (child_id, date, check_in_time, check_out_time, is_present)
                VALUES ($1, $2, $3, $4, TRUE)
                ON CONFLICT (child_id, date) DO NOTHING
            """, cid, hist_date, hist_checkin, hist_checkout)

            await conn.execute("""
                INSERT INTO daily_reports (child_id, date, narrative, meals, nap_start, nap_end, mood, activities, sent_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (child_id, date) DO NOTHING
            """, cid, hist_date, narrative,
                '{"breakfast": "oatmeal", "lunch": "sandwich and fruit", "snack": "crackers and cheese"}',
                nap_start, nap_end, mood,
                ['circle_time', 'outdoor_play', 'art', 'storytime'],
                hist_checkout)

    # ── Pre-loaded Alerts ─────────────────────────────────────────────────────
    maria_expiry_str = (today + timedelta(days=23)).strftime('%B %d, %Y')
    alerts_data = [
        {
            "severity": "warning",
            "category": "compliance",
            "title": "CPR/First Aid Expiring Soon — Maria Rodriguez",
            "body": f"Maria Rodriguez's CPR/First Aid certification expires in 23 days (on {maria_expiry_str}). Florida requires all lead teachers to maintain current CPR certification.",
            "action_label": "Send Reminder",
            "action_url": None,
        },
        {
            "severity": "critical",
            "category": "compliance",
            "title": "Continuing Education EXPIRED — James Thompson",
            "body": "James Thompson's continuing education certification expired 45 days ago. This must be resolved before the next state inspection.",
            "action_label": "View Details",
            "action_url": None,
        },
        {
            "severity": "warning",
            "category": "ratio",
            "title": "Toddler Room B — One Call-Out From Ratio Violation",
            "body": "Toddler Room B currently has 11 children and 2 staff (ratio: 1:5.5, required: 1:6). If one staff member calls out, the room will be out of compliance.",
            "action_label": "View Room",
            "action_url": None,
        },
        {
            "severity": "info",
            "category": "enrollment",
            "title": "Re-Enrollment Reminder — Thompson Family",
            "body": "The Thompson family (Emma Thompson, Preschool 1) has not re-enrolled for the upcoming semester. Deadline is in 14 days.",
            "action_label": "Contact Family",
            "action_url": None,
        },
        {
            "severity": "warning",
            "category": "financial",
            "title": "Enrollment Below Break-Even Threshold",
            "body": "Current enrollment is 42/52 (81%). Your estimated break-even occupancy is 85% (44 children). Consider outreach to waitlisted families.",
            "action_label": "View Waitlist",
            "action_url": None,
        },
    ]

    for alert in alerts_data:
        await conn.execute("""
            INSERT INTO alerts (center_id, severity, category, title, body, action_label, action_url, is_resolved)
            VALUES ($1, $2, $3, $4, $5, $6, $7, FALSE)
        """, center_id, alert["severity"], alert["category"], alert["title"],
            alert["body"], alert["action_label"], alert["action_url"])

    print(f"✓ Seeded Sunshine Learning Center with 42 active children, 9 staff, 5 alerts")
    return center_id
