from typing import Any

from sqlalchemy.orm import Session

from app.concepts.notification import actions as notification_actions
from app.concepts.notification.models import NotificationIn
from app.concepts.pet import actions as pet_actions
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetStatus
from app.core import ActionRecord
from app.engine import engine


@engine.guard("reservation", "create")
async def guard_pet_must_be_available_for_reservation(
    db: Session, kwargs: dict[str, Any]
) -> None:
    from app.concepts.reservation.models import ReservationIn

    data = kwargs.get("data")
    if not isinstance(data, ReservationIn):
        raise TypeError("Expected ReservationIn")

    pet = pet_store.get_pet(db, data.pet_id)
    if not pet:
        raise ValueError(f"Pet {data.pet_id} does not exist")
    if pet.status != PetStatus.AVAILABLE.value:
        raise ValueError(f"Pet {data.pet_id} is not available for reservation")


async def _undo_pet_hold(db: Session, record: ActionRecord) -> None:
    await pet_actions.mark_available(db, record.payload.pet_id)


@engine.on("reservation", "create", compensate=_undo_pet_hold)
async def sync_hold_pet_on_reservation(db: Session, record: ActionRecord) -> None:
    await pet_actions.mark_unavailable(db, record.payload.pet_id, reason="reserved")


@engine.on("reservation", "create")
async def sync_notify_reservation_created(db: Session, record: ActionRecord) -> None:
    notification_data = NotificationIn(
        recipient_email=record.payload.customer_email,
        subject="Your reservation is confirmed",
        body=(
            f"Hi {record.payload.customer_name}, your pet is reserved for 48 hours. "
            f"Complete your adoption before {record.payload.expires_at.strftime('%b %d at %I:%M %p')}."
        ),
    )
    await notification_actions.send(db, notification_data)


@engine.on("reservation", "expire")
@engine.on("reservation", "cancel")
async def sync_release_pet_on_reservation_end(
    db: Session, record: ActionRecord
) -> None:
    await pet_actions.mark_available(db, record.payload.pet_id)


@engine.on("reservation", "expire")
async def sync_cancel_appointments_on_expiry(
    db: Session, record: ActionRecord
) -> None:
    from app.concepts.appointments import actions as appt_actions
    from app.concepts.appointments import store as appt_store

    appointments = appt_store.get_active_for_pet_and_customer(
        db,
        pet_id=record.payload.pet_id,
        customer_email=record.payload.customer_email,
    )
    for appt in appointments:
        await engine.fire(
            db,
            "appointment",
            "cancel",
            appt_actions.cancel,
            appointment_id=appt.id,
        )


@engine.on("reservation", "expire")
async def sync_notify_reservation_expired(db: Session, record: ActionRecord) -> None:
    notification_data = NotificationIn(
        recipient_email=record.payload.customer_email,
        subject="Your reservation has expired",
        body=(
            f"Hi {record.payload.customer_name}, your reservation for pet "
            f"{record.payload.pet_id} has expired and the pet is now available again."
        ),
    )
    await notification_actions.send(db, notification_data)


@engine.on("reservation", "convert_to_adoption")
async def sync_create_adoption_from_reservation(
    db: Session, record: ActionRecord
) -> None:
    from app.concepts.adoption.models import AdoptionIn

    data = AdoptionIn(
        reservation_id=record.payload.id,
        adopter_name=record.payload.customer_name,
        adopter_email=record.payload.customer_email,
    )
    from app.concepts.adoption import actions as adoption_actions

    await engine.fire(
        db,
        "adoption",
        "process",
        adoption_actions.process,
        data=data,
        pet_id=record.payload.pet_id,
    )
