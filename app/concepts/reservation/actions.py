from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import ReservationIn, ReservationOut, ReservationStatus


class ReservationNotFoundError(Exception):
    pass


class ReservationNotActiveError(Exception):
    pass


class PetAlreadyReservedError(Exception):
    pass


async def create(db: Session, data: ReservationIn) -> ActionRecord:
    existing = store.get_active_reservation_for_pet(db, data.pet_id)
    if existing:
        raise PetAlreadyReservedError(f"Pet {data.pet_id} already has an active reservation")

    reservation_db = store.create_reservation(
        db,
        pet_id=data.pet_id,
        customer_name=data.customer_name,
        customer_email=data.customer_email,
    )
    reservation_out = ReservationOut.model_validate(reservation_db)
    return ActionRecord.make("reservation", "create", reservation_out)


async def convert_to_adoption(db: Session, reservation_id: str) -> ActionRecord:
    reservation_db = store.get_reservation(db, reservation_id)
    if not reservation_db:
        raise ReservationNotFoundError(f"Reservation {reservation_id} not found")
    if reservation_db.status != ReservationStatus.ACTIVE.value:
        raise ReservationNotActiveError(
            f"Reservation {reservation_id} is {reservation_db.status}, not active"
        )

    updated = store.set_status(db, reservation_id, ReservationStatus.CONVERTED)
    reservation_out = ReservationOut.model_validate(updated)
    return ActionRecord.make("reservation", "convert_to_adoption", reservation_out)


async def expire(db: Session, reservation_id: str) -> ActionRecord:
    reservation_db = store.get_reservation(db, reservation_id)
    if not reservation_db:
        raise ReservationNotFoundError(f"Reservation {reservation_id} not found")

    now = datetime.now(UTC)
    expires_at = reservation_db.expires_at.replace(tzinfo=UTC)
    if expires_at > now:
        raise ReservationNotActiveError(f"Reservation {reservation_id} has not yet expired")

    updated = store.set_status(db, reservation_id, ReservationStatus.EXPIRED)
    reservation_out = ReservationOut.model_validate(updated)
    return ActionRecord.make("reservation", "expire", reservation_out)


async def cancel(db: Session, reservation_id: str) -> ActionRecord:
    reservation_db = store.get_reservation(db, reservation_id)
    if not reservation_db:
        raise ReservationNotFoundError(f"Reservation {reservation_id} not found")
    if reservation_db.status != ReservationStatus.ACTIVE.value:
        raise ReservationNotActiveError(f"Reservation {reservation_id} is not active")

    updated = store.set_status(db, reservation_id, ReservationStatus.CANCELLED)
    reservation_out = ReservationOut.model_validate(updated)
    return ActionRecord.make("reservation", "cancel", reservation_out)
