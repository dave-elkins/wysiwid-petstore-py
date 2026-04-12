from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import PetIn, PetOut, PetStatus


class PetNotFoundError(Exception):
    pass


class PetNotAvailableError(Exception):
    pass


def add(db: Session, data: PetIn) -> ActionRecord:
    """Add a new pet to the store inventory."""
    pet_db = store.create_pet(
        db,
        name=data.name,
        species=data.species,
        breed=data.breed,
        age_years=data.age_years,
    )
    pet_out = PetOut.model_validate(pet_db)
    return ActionRecord.make("pet", "add", pet_out)


def remove(db: Session, pet_id: str) -> ActionRecord:
    """Remove a pet from the store entirely."""
    pet_db = store.get_pet(db, pet_id)
    if not pet_db:
        raise PetNotFoundError(f"Pet {pet_id} not found")

    pet_out = PetOut.model_validate(pet_db)
    store.delete_pet(db, pet_id)
    return ActionRecord.make("pet", "remove", pet_out)


async def mark_unavailable(
    db: Session, pet_id: str, reason: str | None = None
) -> ActionRecord:
    """Mark a pet as unavailable (adopted, sick, reserved, etc.)."""
    pet_db = store.get_pet(db, pet_id)
    if not pet_db:
        raise PetNotFoundError(f"Pet {pet_id} not found")
    if pet_db.status == PetStatus.UNAVAILABLE.value:
        raise PetNotAvailableError(f"Pet {pet_id} is already unavailable")

    updated = store.set_pet_status(db, pet_id, PetStatus.UNAVAILABLE)
    pet_out = PetOut.model_validate(updated)
    return ActionRecord.make("pet", "mark_unavailable", pet_out)


async def mark_available(db: Session, pet_id: str) -> ActionRecord:
    """Mark a previously unavailable pet as available again."""
    pet_db = store.get_pet(db, pet_id)
    if not pet_db:
        raise PetNotFoundError(f"Pet {pet_id} not found")

    updated = store.set_pet_status(db, pet_id, PetStatus.AVAILABLE)
    pet_out = PetOut.model_validate(updated)
    return ActionRecord.make("pet", "mark_available", pet_out)


def get(db: Session, pet_id: str) -> PetOut:
    """Get a single pet by ID. Not an action — no ActionRecord."""
    pet_db = store.get_pet(db, pet_id)
    if not pet_db:
        raise PetNotFoundError(f"Pet {pet_id} not found")
    return PetOut.model_validate(pet_db)


def list_all(db: Session, status: PetStatus | None = None) -> list[PetOut]:
    """List pets, optionally filtered by status. Not an action — no ActionRecord."""
    pets = store.get_all_pets(db, status)
    return [PetOut.model_validate(p) for p in pets]
