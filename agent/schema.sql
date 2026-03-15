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
