import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from .models import ReservationDB, ReservationStatus

RESERVATION_WINDOW_HOURS = 48


def create_reservation(
    db: Session, pet_id: str, customer_name: str, customer_email: str
) -> ReservationDB:
    now = datetime.now(UTC)
    reservation = ReservationDB(
        id=str(uuid.uuid4()),
        pet_id=pet_id,
        customer_name=customer_name,
        customer_email=customer_email,
        created_at=now,
        expires_at=now + timedelta(hours=RESERVATION_WINDOW_HOURS),
        status=ReservationStatus.ACTIVE.value,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation


def get_reservation(db: Session, reservation_id: str) -> ReservationDB | None:
    return (
        db.query(ReservationDB).filter(ReservationDB.id == reservation_id).first()
    )


def get_active_reservation_for_pet(db: Session, pet_id: str) -> ReservationDB | None:
    return (
        db.query(ReservationDB)
        .filter(
            ReservationDB.pet_id == pet_id,
            ReservationDB.status == ReservationStatus.ACTIVE.value,
        )
        .first()
    )


def set_status(
    db: Session, reservation_id: str, status: ReservationStatus
) -> ReservationDB | None:
    reservation = get_reservation(db, reservation_id)
    if reservation:
        reservation.status = status.value
        db.commit()
        db.refresh(reservation)
    return reservation
