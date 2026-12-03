import os
from datetime import date, timedelta

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq

from modules.database import get_connection

load_dotenv()


@tool
def count_active_members():
    """Count the members who currently have active memberships."""
    conn = get_connection()
    result = conn.execute("""
        SELECT COUNT(DISTINCT member_id)
        FROM memberships
        WHERE status = 'Active'
        AND date(expiry_date) >= date('now', 'localtime')
    """).fetchone()
    conn.close()
    return f"The gym currently has {result[0]} active members."


@tool
def get_today_attendance():
    """Find today's attendance count and the names of members who attended."""
    conn = get_connection()
    records = conn.execute("""
        SELECT members.name, attendance.check_in
        FROM attendance
        JOIN members ON attendance.member_id = members.id
        WHERE attendance.attendance_date = date('now', 'localtime')
        ORDER BY attendance.check_in
    """).fetchall()
    conn.close()

    if not records:
        return "No attendance has been recorded today."

    details = [
        f"{row['name']} - Check-in: {row['check_in']}"
        for row in records
    ]
    return f"Today's attendance: {len(records)} members.\n" + "\n".join(details)


@tool
def check_membership_expiry(days: int = 7):
    """Find active memberships expiring in the next number of days. Default is 7."""
    if days < 1 or days > 365:
        return "Please provide a number of days between 1 and 365."

    today = date.today()
    end_date = today + timedelta(days=days)
    conn = get_connection()
    records = conn.execute("""
        SELECT members.name, members.email,
               memberships.plan, memberships.expiry_date
        FROM memberships
        JOIN members ON memberships.member_id = members.id
        WHERE memberships.status = 'Active'
        AND date(memberships.expiry_date) BETWEEN date(?) AND date(?)
        ORDER BY memberships.expiry_date
    """, (today.isoformat(), end_date.isoformat())).fetchall()
    conn.close()

    if not records:
        return f"No memberships are expiring in the next {days} days."

    details = [
        f"{row['name']} | {row['email']} | {row['plan']} | Expires: {row['expiry_date']}"
        for row in records
    ]
    return (
        f"Found {len(records)} memberships expiring in the next {days} days:\n"
        + "\n".join(details)
    )


@tool
def get_inactive_members(days: int = 15):
    """Find members who have not attended in the specified number of days, including never-attended members."""
    if days < 1 or days > 365:
        return "Please provide a number of days between 1 and 365."

    cutoff_date = (date.today() - timedelta(days=days)).isoformat()
    conn = get_connection()
    records = conn.execute("""
        SELECT members.name, members.email,
               MAX(attendance.attendance_date) AS last_visit
        FROM members
        LEFT JOIN attendance ON members.id = attendance.member_id
        GROUP BY members.id
        HAVING last_visit IS NULL OR date(last_visit) <= date(?)
        ORDER BY last_visit
    """, (cutoff_date,)).fetchall()
    conn.close()

    if not records:
        return f"No inactive members found for the {days}-day condition."

    details = []
    for row in records:
        last_visit = row['last_visit'] or 'Never attended'
        details.append(f"{row['name']} | {row['email']} | Last visit: {last_visit}")

    return (
        f"Found {len(records)} inactive members using a {days}-day condition:\n"
        + "\n".join(details)
    )


@tool
def calculate_monthly_revenue():
    """Calculate the total paid revenue for the current calendar month."""
    current_month = date.today().strftime('%Y-%m')
    conn = get_connection()
    result = conn.execute("""
        SELECT COALESCE(SUM(amount), 0), COUNT(*)
        FROM payments
        WHERE status = 'Paid'
        AND strftime('%Y-%m', payment_date) = ?
    """, (current_month,)).fetchone()
    conn.close()

    return (
        f"Revenue for {current_month}: Rs. {result[0]:,.2f}. "
        f"Number of paid transactions: {result[1]}."
    )


def create_fitpilot_agent():
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        raise ValueError('GROQ_API_KEY was not found. Please check your .env file.')

    model = ChatGroq(
        model='openai/gpt-oss-20b',
        temperature=0,
        api_key=api_key
    )

    agent = create_agent(
        model=model,
        tools=[
            count_active_members,
            get_today_attendance,
            check_membership_expiry,
            get_inactive_members,
            calculate_monthly_revenue,
        ],
        system_prompt="""
You are FitPilot AI, an intelligent gym management assistant.
Help the gym administrator understand information stored in the gym database.

Rules:
1. Use database tools whenever a question requires actual gym data.
2. Never invent member counts, attendance, membership details, or revenue.
3. Explain tool results clearly and concisely.
4. Use tool parameters when the user specifies a time period.
5. If a tool returns no records, say so clearly.
6. You may answer general gym-management questions, but distinguish general
   guidance from information retrieved from the database.
7. Do not provide medical diagnoses or replace professional fitness or medical advice.
8. Do not claim to change records. Changes are handled separately through a
   confirmation preview in the application.
"""
    )
    return agent
