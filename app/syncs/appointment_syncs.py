from typing import Any

from sqlalchemy.orm import Session

from app.concepts.appointments.models import AppointmentIn
from app.concepts.pet import store as pet_store
from app.engine import engine


class PetNotFoundError(Exception):
    pass


@engine.guard("appointment", "book")
async def guard_pet_must_exist(db: Session, kwargs: dict[str, Any]) -> None:
    data = kwargs.get("data")
    if not isinstance(data, AppointmentIn):
        raise TypeError("Expected AppointmentIn")
    pet = pet_store.get_pet(db, data.pet_id)

    if not pet:
        raise PetNotFoundError(f"Pet {data.pet_id} does not exist")
