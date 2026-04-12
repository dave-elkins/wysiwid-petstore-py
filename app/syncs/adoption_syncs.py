from typing import Any

from sqlalchemy.orm import Session

from app.concepts.adoption.models import AdoptionIn
from app.concepts.notification import actions as notification_actions
from app.concepts.notification.models import NotificationIn
from app.concepts.pet import actions as pet_actions
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetStatus
from app.core import ActionRecord
from app.engine import engine


class PetNotAvailableForAdoptionError(Exception):
    pass


@engine.guard("adoption", "process")
async def guard_pet_must_be_available(db: Session, kwargs: dict[str, Any]) -> None:
    """Block adoption.process if the target pet is not available."""
    data = kwargs.get("data")
    if not isinstance(data, AdoptionIn):
        raise TypeError("Expected AdoptionIn")
    pet = pet_store.get_pet(db, data.pet_id)

    if not pet:
        raise PetNotAvailableForAdoptionError(f"Pet {data.pet_id} does not exist")
    if pet.status != PetStatus.AVAILABLE:
        raise PetNotAvailableForAdoptionError(
            f"Pet {data.pet_id} is not available for adoption"
        )


async def _undo_mark_pet_unavailable(db: Session, record: ActionRecord) -> None:
    """Compensate: if the adoption sync chain fails, re-mark the pet as available."""
    await pet_actions.mark_available(db, record.payload.pet_id)


@engine.on("adoption", "process", compensate=_undo_mark_pet_unavailable)
async def sync_mark_pet_unavailable(db: Session, record: ActionRecord) -> None:
    """When an adoption is processed, mark the pet as unavailable."""
    pet_id = record.payload.pet_id
    await pet_actions.mark_unavailable(db, pet_id, reason="adopted")


@engine.on("adoption", "process")
async def sync_send_adoption_confirmation(db: Session, record: ActionRecord) -> None:
    """When an adoption is processed, send a confirmation to the adopter."""
    notification_data = NotificationIn(
        recipient_email=record.payload.adopter_email,
        subject="Adoption confirmed!",
        body=f"Hi {record.payload.adopter_name}, your adoption has been confirmed.",
    )
    await notification_actions.send(db, notification_data)
