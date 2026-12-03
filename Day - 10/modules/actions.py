import os
import re
from datetime import date, datetime
from typing import Literal, Optional

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel

from modules.database import (
    add_member,
    add_appointment,
    mark_attendance,
    update_appointment_status,
    add_payment,
    get_members,
    get_trainers,
    get_appointments,
    get_connection,
)

load_dotenv()


class ActionPlan(BaseModel):
    action: Literal[
        "register_member", "book_appointment", "mark_attendance",
        "cancel_appointment", "record_payment",
        "update_member", "update_trainer", "update_membership",
        "update_appointment", "update_payment", "none",
    ] = "none"

    member_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    joining_date: Optional[str] = None
    trainer_name: Optional[str] = None
    appointment_date: Optional[str] = None
    appointment_time: Optional[str] = None
    purpose: Optional[str] = None
    appointment_id: Optional[int] = None
    attendance_date: Optional[str] = None
    check_in: Optional[str] = None
    amount: Optional[float] = None
    payment_date: Optional[str] = None
    payment_method: Optional[str] = None
    payment_status: Optional[str] = None
    description: Optional[str] = None

    # Update lookup fields. Use exact email for members/trainers and ID for other records.
    target_email: Optional[str] = None
    target_name: Optional[str] = None
    record_id: Optional[int] = None

    # Proposed replacement values. None means "leave unchanged".
    new_name: Optional[str] = None
    new_email: Optional[str] = None
    new_phone: Optional[str] = None
    new_joining_date: Optional[str] = None
    new_specialization: Optional[str] = None
    new_plan: Optional[str] = None
    new_start_date: Optional[str] = None
    new_expiry_date: Optional[str] = None
    new_amount: Optional[float] = None
    new_status: Optional[str] = None
    new_appointment_date: Optional[str] = None
    new_appointment_time: Optional[str] = None
    new_purpose: Optional[str] = None
    new_payment_date: Optional[str] = None
    new_payment_method: Optional[str] = None
    new_payment_status: Optional[str] = None
    new_description: Optional[str] = None


def _get_model():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY was not found. Please check your .env file.")
    return ChatGroq(model="openai/gpt-oss-20b", temperature=0, api_key=api_key)


def plan_action(user_request):
    """Turn a natural-language request into a proposal. This function never writes to the DB."""
    today = date.today().isoformat()
    prompt = f"""
You are the action planner for FitPilot AI, a gym management application.
Today is {today}. Return JSON matching the ActionPlan schema only.
Do not execute actions and do not claim anything has been saved.

CREATE ACTIONS:
- register_member: member_name and email required; phone/joining_date optional.
- book_appointment: member_name, trainer_name, appointment_date, appointment_time required.
- mark_attendance: member_name required; attendance_date/check_in optional.
- cancel_appointment: appointment_id required.
- record_payment: member_name, amount, payment_method required; payment_date/status/description optional.

UPDATE ACTIONS:
- update_member: identify the EXISTING member using target_email OR exact target_name. Set one or more of new_name, new_email, new_phone, new_joining_date.
- update_trainer: identify the EXISTING trainer using target_email OR exact target_name. Set one or more of new_name, new_email, new_phone, new_specialization.
- update_membership: record_id is the membership ID. Set one or more of new_plan, new_start_date, new_expiry_date, new_amount, new_status.
- update_appointment: record_id is the appointment ID. Set one or more of new_appointment_date, new_appointment_time, new_purpose, new_status.
- update_payment: record_id is the payment ID. Set one or more of new_amount, new_payment_date, new_payment_method, new_payment_status, new_description.

Rules:
1. Select an update action only when the user clearly asks to CHANGE/EDIT/UPDATE an existing record.
2. Never invent an email, record ID, name, amount, or new value. If the identifying email/ID is missing, leave it null.
3. For updates, only fill fields the user explicitly wants changed. Do not fill unchanged fields.
4. Relative dates such as tomorrow must become YYYY-MM-DD. Times must become HH:MM (24-hour).
5. Valid payment methods: Cash, UPI, Card, Bank Transfer. Payment statuses: Paid, Pending.
6. Appointment statuses: Scheduled, Completed, Cancelled. Membership statuses: Active, Expired, Cancelled.
7. If the request is a question or unclear, use action='none'.
8. Use null for all irrelevant fields.

User request:
{user_request}
"""
    plan = _get_model().with_structured_output(
        ActionPlan, method="json_mode"
    ).invoke(prompt)

    # Fallback for a common natural-language request that the model may
    # mistakenly classify as a normal question: adding a phone number to an
    # already registered member. Match the member against the database rather
    # than guessing their identity. This still only creates a preview.
    if plan.action == "none":
        request_lower = user_request.casefold()
        mentions_phone = any(word in request_lower for word in ("phone", "phn", "mobile", "contact number"))
        mentions_change = any(word in request_lower for word in ("update", "change", "edit", "modify"))
        mentions_existing = any(word in request_lower for word in ("already", "existing", "member here", "member already"))
        phone_match = re.search(r"(?<!\d)(?:\+91[\s-]?)?(\d{10})(?!\d)", user_request)

        if mentions_phone and (mentions_change or mentions_existing) and phone_match:
            matched_members = []
            for member in get_members():
                member_name = str(member["name"]).strip()
                if member_name and re.search(
                    rf"(?<![\w]){re.escape(member_name)}(?![\w])",
                    user_request,
                    flags=re.IGNORECASE,
                ):
                    matched_members.append(member_name)

            # Only proceed when exactly one existing member matches.
            unique_names = list(dict.fromkeys(matched_members))
            if len(unique_names) == 1:
                return ActionPlan(
                    action="update_member",
                    target_name=unique_names[0],
                    new_phone=phone_match.group(1),
                )

    return plan


UPDATE_FIELDS = {
    "update_member": ["new_name", "new_email", "new_phone", "new_joining_date"],
    "update_trainer": ["new_name", "new_email", "new_phone", "new_specialization"],
    "update_membership": ["new_plan", "new_start_date", "new_expiry_date", "new_amount", "new_status"],
    "update_appointment": ["new_appointment_date", "new_appointment_time", "new_purpose", "new_status"],
    "update_payment": ["new_amount", "new_payment_date", "new_payment_method", "new_payment_status", "new_description"],
}


def get_missing_fields(plan):
    required = {
        "register_member": ["member_name", "email"],
        "book_appointment": ["member_name", "trainer_name", "appointment_date", "appointment_time"],
        "mark_attendance": ["member_name"],
        "cancel_appointment": ["appointment_id"],
        "record_payment": ["member_name", "amount", "payment_method"],
        "update_member": ["target_email or target name"],
        "update_trainer": ["target_email or target name"],
        "update_membership": ["record_id"],
        "update_appointment": ["record_id"],
        "update_payment": ["record_id"],
        "none": [],
    }
    missing = []
    for field in required.get(plan.action, []):
        if field == "target_email or target name":
            if not (plan.target_email or plan.target_name):
                missing.append("existing member/trainer email or exact name")
            continue
        value = getattr(plan, field, None)
        if value is None or (isinstance(value, str) and not value.strip()):
            missing.append(field.replace("_", " "))
    if plan.action in UPDATE_FIELDS and not any(getattr(plan, f) is not None for f in UPDATE_FIELDS[plan.action]):
        missing.append("at least one new value to update")
    return missing


def _update_target(plan):
    conn = get_connection()
    try:
        if plan.action == "update_member":
            if plan.target_email:
                rows = conn.execute("SELECT * FROM members WHERE lower(email)=lower(?)", (plan.target_email,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM members WHERE lower(name)=lower(?)", (plan.target_name,)).fetchall()
            if len(rows) > 1:
                return {"_ambiguous": True}
            row = rows[0] if rows else None
        elif plan.action == "update_trainer":
            if plan.target_email:
                rows = conn.execute("SELECT * FROM trainers WHERE lower(email)=lower(?)", (plan.target_email,)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM trainers WHERE lower(name)=lower(?)", (plan.target_name,)).fetchall()
            if len(rows) > 1:
                return {"_ambiguous": True}
            row = rows[0] if rows else None
        elif plan.action == "update_membership":
            row = conn.execute("SELECT memberships.*, members.name AS member_name FROM memberships JOIN members ON members.id=memberships.member_id WHERE memberships.id=?", (plan.record_id,)).fetchone()
        elif plan.action == "update_appointment":
            row = conn.execute("SELECT appointments.*, members.name AS member_name, trainers.name AS trainer_name FROM appointments JOIN members ON members.id=appointments.member_id JOIN trainers ON trainers.id=appointments.trainer_id WHERE appointments.id=?", (plan.record_id,)).fetchone()
        elif plan.action == "update_payment":
            row = conn.execute("SELECT payments.*, members.name AS member_name FROM payments JOIN members ON members.id=payments.member_id WHERE payments.id=?", (plan.record_id,)).fetchone()
        else:
            return None
        return dict(row) if row else None
    finally:
        conn.close()


def get_action_preview(plan):
    labels = {
        "register_member": "Register Member", "book_appointment": "Book Appointment",
        "mark_attendance": "Mark Attendance", "cancel_appointment": "Cancel Appointment",
        "record_payment": "Record Payment", "update_member": "Update Member",
        "update_trainer": "Update Trainer", "update_membership": "Update Membership",
        "update_appointment": "Update Appointment", "update_payment": "Update Payment",
        "none": "No Action",
    }
    details = [f"Action: {labels.get(plan.action, plan.action)}"]
    fields = [
        ("Member", plan.member_name), ("Email", plan.email), ("Phone", plan.phone),
        ("Joining date", plan.joining_date), ("Trainer", plan.trainer_name),
        ("Appointment ID", plan.appointment_id), ("Appointment date", plan.appointment_date),
        ("Appointment time", plan.appointment_time), ("Purpose", plan.purpose),
        ("Attendance date", plan.attendance_date), ("Check-in time", plan.check_in),
        ("Amount", f"₹{plan.amount:,.2f}" if plan.amount is not None else None),
        ("Payment date", plan.payment_date), ("Payment method", plan.payment_method),
        ("Payment status", plan.payment_status), ("Description", plan.description),
    ]
    for label, value in fields:
        if value is not None and value != "":
            details.append(f"{label}: {value}")

    if plan.action in UPDATE_FIELDS:
        current = _update_target(plan)
        if current is None:
            details.append("Existing record: NOT FOUND. Check the email or record ID.")
        elif current.get("_ambiguous"):
            details.append("More than one record matches this name. Please use the exact existing email address.")
        else:
            details.append("Current record details:")
            for key, value in current.items():
                if key not in ("member_id", "trainer_id"):
                    details.append(f"  {key.replace('_', ' ').title()}: {value}")

            column_by_field = {
                "new_name": "name", "new_email": "email", "new_phone": "phone",
                "new_joining_date": "joining_date", "new_specialization": "specialization",
                "new_plan": "plan", "new_start_date": "start_date",
                "new_expiry_date": "expiry_date", "new_amount": "amount",
                "new_status": "status", "new_appointment_date": "appointment_date",
                "new_appointment_time": "appointment_time", "new_purpose": "purpose",
                "new_payment_date": "payment_date", "new_payment_method": "payment_method",
                "new_payment_status": "status", "new_description": "description",
            }
            details.append("Proposed changes (current value → new value):")
            for field in UPDATE_FIELDS[plan.action]:
                new_value = getattr(plan, field)
                if new_value is not None:
                    column = column_by_field[field]
                    details.append(f"  {column.replace('_', ' ').title()}: {current.get(column)} → {new_value}")
    return details


def _find_one_by_name(records, name, entity_label):
    matches = [row for row in records if row["name"].strip().casefold() == name.strip().casefold()]
    if not matches:
        raise ValueError(f"No {entity_label} found with the exact name '{name}'.")
    if len(matches) > 1:
        raise ValueError(f"More than one {entity_label} has the name '{name}'. Please use a unique name.")
    return matches[0]


def _valid_iso_date(value, field_label):
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError):
        raise ValueError(f"Please provide a valid {field_label} in YYYY-MM-DD format.")


def _execute_update(plan):
    if get_missing_fields(plan):
        return False, "Please provide: " + ", ".join(get_missing_fields(plan)) + "."

    current = _update_target(plan)
    if current is None:
        return False, "The record to update was not found. Check its email, name, or record ID."
    if current.get("_ambiguous"):
        return False, "More than one record matches that name. Please identify the record using its exact email address."

    table_by_action = {
        "update_member": ("members", {"new_name": "name", "new_email": "email", "new_phone": "phone", "new_joining_date": "joining_date"}),
        "update_trainer": ("trainers", {"new_name": "name", "new_email": "email", "new_phone": "phone", "new_specialization": "specialization"}),
        "update_membership": ("memberships", {"new_plan": "plan", "new_start_date": "start_date", "new_expiry_date": "expiry_date", "new_amount": "amount", "new_status": "status"}),
        "update_appointment": ("appointments", {"new_appointment_date": "appointment_date", "new_appointment_time": "appointment_time", "new_purpose": "purpose", "new_status": "status"}),
        "update_payment": ("payments", {"new_amount": "amount", "new_payment_date": "payment_date", "new_payment_method": "payment_method", "new_payment_status": "status", "new_description": "description"}),
    }
    table, mapping = table_by_action[plan.action]
    updates = {}
    for source, column in mapping.items():
        value = getattr(plan, source)
        if value is not None:
            updates[column] = value

    date_columns = {"joining_date", "start_date", "expiry_date", "appointment_date", "payment_date"}
    for column in date_columns.intersection(updates):
        updates[column] = _valid_iso_date(updates[column], column.replace("_", " "))
    if "appointment_time" in updates:
        try:
            updates["appointment_time"] = datetime.strptime(updates["appointment_time"], "%H:%M").strftime("%H:%M")
        except ValueError:
            return False, "Appointment time must use HH:MM format."
    if "amount" in updates and float(updates["amount"]) <= 0:
        return False, "Amount must be greater than zero."
    if "status" in updates:
        allowed = {
            "memberships": ["Active", "Expired", "Cancelled"],
            "appointments": ["Scheduled", "Completed", "Cancelled"],
            "payments": ["Paid", "Pending"],
        }.get(table, [])
        if updates["status"] not in allowed:
            return False, f"Status must be one of: {', '.join(allowed)}."
    if "payment_method" in updates and updates["payment_method"] not in ["Cash", "UPI", "Card", "Bank Transfer"]:
        return False, "Payment method must be Cash, UPI, Card, or Bank Transfer."

    if not updates:
        return False, "No changes were provided."

    conn = get_connection()
    try:
        set_clause = ", ".join(f"{column} = ?" for column in updates)
        values = list(updates.values())
        if plan.action in ("update_member", "update_trainer"):
            where, key = "id = ?", current["id"]
        else:
            where, key = "id = ?", plan.record_id
        cursor = conn.execute(f"UPDATE {table} SET {set_clause} WHERE {where}", values + [key])
        if cursor.rowcount == 0:
            return False, "No record was updated. Please verify the identifier."
        conn.commit()
        return True, f"{table[:-1].capitalize()} record updated successfully."
    except Exception as error:
        return False, f"Update failed: {error}"
    finally:
        conn.close()


def execute_action(plan_data):
    """Execute a prepared action only after the administrator confirms it."""
    plan = plan_data if isinstance(plan_data, ActionPlan) else ActionPlan.model_validate(plan_data)
    missing = get_missing_fields(plan)
    if missing:
        return False, "Please provide: " + ", ".join(missing) + "."
    try:
        if plan.action in UPDATE_FIELDS:
            return _execute_update(plan)
        if plan.action == "register_member":
            return add_member(plan.member_name.strip(), plan.email.strip().lower(), (plan.phone or "").strip(), _valid_iso_date(plan.joining_date or date.today().isoformat(), "joining date"))
        if plan.action == "book_appointment":
            member = _find_one_by_name(get_members(), plan.member_name, "member")
            trainer = _find_one_by_name(get_trainers(), plan.trainer_name, "trainer")
            appointment_date = _valid_iso_date(plan.appointment_date, "appointment date")
            if appointment_date < date.today().isoformat():
                return False, "Appointment date cannot be in the past."
            try:
                appointment_time = datetime.strptime(plan.appointment_time, "%H:%M").strftime("%H:%M")
            except (TypeError, ValueError):
                return False, "Please provide appointment time in HH:MM format."
            return add_appointment(member["id"], trainer["id"], appointment_date, appointment_time, (plan.purpose or "").strip())
        if plan.action == "mark_attendance":
            member = _find_one_by_name(get_members(), plan.member_name, "member")
            return mark_attendance(member["id"], _valid_iso_date(plan.attendance_date or date.today().isoformat(), "attendance date"), plan.check_in or datetime.now().strftime("%H:%M:%S"))
        if plan.action == "cancel_appointment":
            appointment = next((row for row in get_appointments() if row["id"] == plan.appointment_id), None)
            if appointment is None:
                return False, "Appointment ID was not found."
            if appointment["status"] != "Scheduled":
                return False, f"Only scheduled appointments can be cancelled. Current status: {appointment['status']}."
            return update_appointment_status(plan.appointment_id, "Cancelled")
        if plan.action == "record_payment":
            member = _find_one_by_name(get_members(), plan.member_name, "member")
            if plan.amount <= 0:
                return False, "Payment amount must be greater than zero."
            if plan.payment_method not in ["Cash", "UPI", "Card", "Bank Transfer"]:
                return False, "Payment method must be Cash, UPI, Card, or Bank Transfer."
            status = plan.payment_status or "Pending"
            if status not in ["Paid", "Pending"]:
                return False, "Payment status must be Paid or Pending."
            return add_payment(member["id"], plan.amount, _valid_iso_date(plan.payment_date or date.today().isoformat(), "payment date"), plan.payment_method, status, (plan.description or "").strip())
        return False, "I could not identify a supported action. Please try a clearer request."
    except (ValueError, TypeError) as error:
        return False, str(error)
    except Exception as error:
        return False, f"Action could not be completed: {error}"
