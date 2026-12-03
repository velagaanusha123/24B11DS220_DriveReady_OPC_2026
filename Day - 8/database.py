
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "fitpilot.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            joining_date TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memberships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            plan TEXT NOT NULL,
            start_date TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'Active',
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            check_in TEXT NOT NULL,
            FOREIGN KEY (member_id) REFERENCES members(id),
            UNIQUE(member_id, attendance_date)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trainers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            specialization TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            trainer_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            purpose TEXT,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (member_id) REFERENCES members(id),
            FOREIGN KEY (trainer_id) REFERENCES trainers(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            status TEXT DEFAULT 'Paid',
            description TEXT,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workout_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            plan_name TEXT NOT NULL,
            fitness_goal TEXT NOT NULL,
            experience_level TEXT NOT NULL,
            days_per_week INTEGER NOT NULL,
            plan_details TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workout_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            exercise_name TEXT NOT NULL,
            sets INTEGER,
            reps INTEGER,
            weight REAL,
            duration_minutes INTEGER,
            workout_date TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fitness_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            goal_type TEXT NOT NULL,
            target_value REAL NOT NULL,
            current_value REAL DEFAULT 0,
            unit TEXT NOT NULL,
            target_date TEXT,
            status TEXT DEFAULT 'Active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (member_id) REFERENCES members(id)
        )
    """)

    conn.commit()
    conn.close()


# MEMBER MANAGEMENT

def add_member(name, email, phone, joining_date):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO members (name, email, phone, joining_date)
            VALUES (?, ?, ?, ?)
        """, (name, email, phone, joining_date))

        conn.commit()
        return True, "Member registered successfully!"

    except sqlite3.IntegrityError:
        return False, "This email is already registered."

    finally:
        conn.close()


def get_members():
    conn = get_connection()
    data = conn.execute(
        "SELECT * FROM members ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return data


# MEMBERSHIP MANAGEMENT

def add_membership(member_id, plan, start_date, expiry_date, amount):
    conn = get_connection()

    try:
        conn.execute("""
            UPDATE memberships
            SET status = 'Expired'
            WHERE member_id = ?
            AND status = 'Active'
        """, (member_id,))

        conn.execute("""
            INSERT INTO memberships
            (member_id, plan, start_date, expiry_date, amount)
            VALUES (?, ?, ?, ?, ?)
        """, (member_id, plan, start_date, expiry_date, amount))

        conn.commit()
        return True, "Membership added successfully!"

    except sqlite3.Error as e:
        return False, str(e)

    finally:
        conn.close()


def get_memberships():
    conn = get_connection()

    data = conn.execute("""
        SELECT memberships.*, members.name, members.email
        FROM memberships
        JOIN members ON memberships.member_id = members.id
        ORDER BY memberships.id DESC
    """).fetchall()

    conn.close()
    return data


# ATTENDANCE MANAGEMENT

def mark_attendance(member_id, attendance_date, check_in):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO attendance
            (member_id, attendance_date, check_in)
            VALUES (?, ?, ?)
        """, (member_id, attendance_date, check_in))

        conn.commit()
        return True, "Attendance recorded successfully!"

    except sqlite3.IntegrityError:
        return False, "Attendance is already recorded for today."

    finally:
        conn.close()


def get_attendance():
    conn = get_connection()

    data = conn.execute("""
        SELECT attendance.*, members.name
        FROM attendance
        JOIN members ON attendance.member_id = members.id
        ORDER BY attendance.id DESC
    """).fetchall()

    conn.close()
    return data


def get_dashboard_stats():
    conn = get_connection()

    total_members = conn.execute(
        "SELECT COUNT(*) FROM members"
    ).fetchone()[0]

    total_attendance = conn.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date = date('now','localtime')
    """).fetchone()[0]

    active_members = conn.execute("""
        SELECT COUNT(DISTINCT member_id)
        FROM memberships
        WHERE status = 'Active'
        AND date(expiry_date) >= date('now','localtime')
    """).fetchone()[0]

    expired_memberships = conn.execute("""
        SELECT COUNT(*)
        FROM memberships
        WHERE date(expiry_date) < date('now','localtime')
    """).fetchone()[0]

    conn.close()

    return (
        total_members,
        active_members,
        total_attendance,
        expired_memberships
    )


# TRAINER MANAGEMENT

def add_trainer(name, email, phone, specialization):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO trainers
            (name, email, phone, specialization)
            VALUES (?, ?, ?, ?)
        """, (name, email, phone, specialization))

        conn.commit()
        return True, "Trainer added successfully!"

    except sqlite3.IntegrityError:
        return False, "A trainer with this email already exists."

    finally:
        conn.close()


def get_trainers():
    conn = get_connection()

    data = conn.execute("""
        SELECT * FROM trainers
        ORDER BY id DESC
    """).fetchall()

    conn.close()
    return data


# APPOINTMENT MANAGEMENT

def add_appointment(
    member_id,
    trainer_id,
    appointment_date,
    appointment_time,
    purpose
):
    conn = get_connection()

    try:
        existing = conn.execute("""
            SELECT id FROM appointments
            WHERE trainer_id = ?
            AND appointment_date = ?
            AND appointment_time = ?
            AND status != 'Cancelled'
        """, (
            trainer_id,
            appointment_date,
            appointment_time
        )).fetchone()

        if existing:
            return False, "This trainer already has an appointment at that time."

        conn.execute("""
            INSERT INTO appointments
            (
                member_id,
                trainer_id,
                appointment_date,
                appointment_time,
                purpose
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            member_id,
            trainer_id,
            appointment_date,
            appointment_time,
            purpose
        ))

        conn.commit()
        return True, "Appointment booked successfully!"

    except sqlite3.Error as e:
        return False, str(e)

    finally:
        conn.close()


def get_appointments():
    conn = get_connection()

    data = conn.execute("""
        SELECT
            appointments.*,
            members.name AS member_name,
            trainers.name AS trainer_name
        FROM appointments
        JOIN members ON appointments.member_id = members.id
        JOIN trainers ON appointments.trainer_id = trainers.id
        ORDER BY appointment_date DESC, appointment_time DESC
    """).fetchall()

    conn.close()
    return data


def update_appointment_status(appointment_id, status):
    if status not in ["Scheduled", "Completed", "Cancelled"]:
        return False, "Invalid appointment status."

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE appointments
            SET status = ?
            WHERE id = ?
        """, (status, appointment_id))

        conn.commit()
        return True, "Appointment status updated."

    except sqlite3.Error as e:
        return False, str(e)

    finally:
        conn.close()


# PAYMENT MANAGEMENT

def add_payment(
    member_id,
    amount,
    payment_date,
    payment_method,
    status,
    description
):
    if amount <= 0:
        return False, "Payment amount must be greater than zero."

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO payments
            (
                member_id,
                amount,
                payment_date,
                payment_method,
                status,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            member_id,
            amount,
            payment_date,
            payment_method,
            status,
            description
        ))

        conn.commit()
        return True, "Payment record added successfully!"

    except sqlite3.Error as e:
        return False, str(e)

    finally:
        conn.close()


def get_payments():
    conn = get_connection()

    data = conn.execute("""
        SELECT
            payments.*,
            members.name AS member_name
        FROM payments
        JOIN members ON payments.member_id = members.id
        ORDER BY payment_date DESC, payments.id DESC
    """).fetchall()

    conn.close()
    return data


def get_total_revenue():
    conn = get_connection()

    total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM payments
        WHERE status = 'Paid'
    """).fetchone()[0]

    conn.close()
    return total


# REPORTS AND ANALYTICS

def get_monthly_revenue():
    conn = get_connection()

    data = conn.execute("""
        SELECT
            strftime('%Y-%m', payment_date) AS month,
            SUM(amount) AS revenue
        FROM payments
        WHERE status = 'Paid'
        GROUP BY strftime('%Y-%m', payment_date)
        ORDER BY month
    """).fetchall()

    conn.close()
    return data


def get_monthly_attendance():
    conn = get_connection()

    data = conn.execute("""
        SELECT
            strftime('%Y-%m', attendance_date) AS month,
            COUNT(*) AS total
        FROM attendance
        GROUP BY strftime('%Y-%m', attendance_date)
        ORDER BY month
    """).fetchall()

    conn.close()
    return data


def get_appointment_summary():
    conn = get_connection()

    data = conn.execute("""
        SELECT status, COUNT(*) AS total
        FROM appointments
        GROUP BY status
    """).fetchall()



    conn.commit()

    conn.close()
    return data
