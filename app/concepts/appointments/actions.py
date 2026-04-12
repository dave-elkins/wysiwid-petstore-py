from datetime import timedelta

from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import AppointmentDB, AppointmentIn, AppointmentOut, AppointmentStatus


class SlotNotAvailableError(Exception):
    pass


class AppointmentNotFoundError(Exception):
    pass


class AppointmentNotBookedError(Exception):
    pass


async def book(db: Session, data: AppointmentIn) -> ActionRecord:
    new_start = (
        data.timeslot.replace(tzinfo=None) if data.timeslot.tzinfo else data.timeslot
    )
    new_end = new_start + timedelta(hours=1)
    existing_appointments = (
        db.query(AppointmentDB)
        .filter(
            AppointmentDB.pet_id == data.pet_id,
            AppointmentDB.status == AppointmentStatus.BOOKED.value,
        )
        .all()
    )

    for appt in existing_appointments:
        appt_start = appt.timeslot
        appt_end = appt_start + timedelta(hours=1)
        if new_start < appt_end and appt_start < new_end:
            raise SlotNotAvailableError(
                f"Pet {data.pet_id} already has an appointment at {appt.timeslot}"
            )

    appt_db = store.create_appointment(
        db,
        pet_id=data.pet_id,
        customer_email=data.customer_email,
        timeslot=data.timeslot,
    )
    appt_out = AppointmentOut.model_validate(appt_db)
    return ActionRecord.make("appointment", "book", appt_out)


async def cancel(db: Session, appointment_id: str) -> ActionRecord:
    appointment = store.get_appointment(db, appointment_id)
    if not appointment:
        raise AppointmentNotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != AppointmentStatus.BOOKED.value:
        raise AppointmentNotBookedError(
            f"Appointment {appointment_id} is not in booked status"
        )

    updated = store.update_appointment_status(
        db, appointment_id, AppointmentStatus.CANCELLED
    )
    appt_out = AppointmentOut.model_validate(updated)
    return ActionRecord.make("appointment", "cancel", appt_out)


async def mark_completed(db: Session, appointment_id: str) -> ActionRecord:
    appointment = store.get_appointment(db, appointment_id)
    if not appointment:
        raise AppointmentNotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != AppointmentStatus.BOOKED.value:
        raise AppointmentNotBookedError(
            f"Appointment {appointment_id} is not in booked status"
        )

    updated = store.update_appointment_status(
        db, appointment_id, AppointmentStatus.COMPLETED
    )
    appt_out = AppointmentOut.model_validate(updated)
    return ActionRecord.make("appointment", "mark_completed", appt_out)


async def mark_missed(db: Session, appointment_id: str) -> ActionRecord:
    appointment = store.get_appointment(db, appointment_id)
    if not appointment:
        raise AppointmentNotFoundError(f"Appointment {appointment_id} not found")
    if appointment.status != AppointmentStatus.BOOKED.value:
        raise AppointmentNotBookedError(
            f"Appointment {appointment_id} is not in booked status"
        )

    updated = store.update_appointment_status(
        db, appointment_id, AppointmentStatus.MISSED
    )
    appt_out = AppointmentOut.model_validate(updated)
    return ActionRecord.make("appointment", "mark_missed", appt_out)
