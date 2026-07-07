import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from .models import AppointmentDB, AppointmentStatus


def create_appointment(
    db: Session, pet_id: str, customer_email: str, timeslot: datetime
) -> AppointmentDB:
    appointment = AppointmentDB(
        id=str(uuid.uuid4()),
        pet_id=pet_id,
        customer_email=customer_email,
        timeslot=timeslot,
        status=AppointmentStatus.BOOKED.value,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def get_appointment(db: Session, appointment_id: str) -> AppointmentDB | None:
    return db.query(AppointmentDB).filter(AppointmentDB.id == appointment_id).first()


def update_appointment_status(
    db: Session, appointment_id: str, status: AppointmentStatus
) -> AppointmentDB | None:
    appointment = get_appointment(db, appointment_id)
    if appointment:
        appointment.status = status.value
        db.commit()
        db.refresh(appointment)
    return appointment


def get_appointments_by_pet(db: Session, pet_id: str) -> list[AppointmentDB]:
    return db.query(AppointmentDB).filter(AppointmentDB.pet_id == pet_id).all()


def get_appointments_by_status(
    db: Session, status: AppointmentStatus
) -> list[AppointmentDB]:
    return db.query(AppointmentDB).filter(AppointmentDB.status == status.value).all()


def get_active_for_pet_and_customer(
    db: Session, pet_id: str, customer_email: str
) -> list[AppointmentDB]:
    return (
        db.query(AppointmentDB)
        .filter(
            AppointmentDB.pet_id == pet_id,
            AppointmentDB.customer_email == customer_email,
            AppointmentDB.status == AppointmentStatus.BOOKED.value,
        )
        .all()
    )


def get_upcoming(db: Session) -> list[AppointmentDB]:
    now = datetime.now()
    return (
        db.query(AppointmentDB)
        .filter(
            AppointmentDB.timeslot > now,
            AppointmentDB.status == AppointmentStatus.BOOKED.value,
        )
        .all()
    )
