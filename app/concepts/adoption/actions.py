from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import AdoptionDB, AdoptionIn, AdoptionOut


class AdoptionAlreadyExistsError(Exception):
    pass


async def process(db: Session, data: AdoptionIn, pet_id: str) -> ActionRecord:
    existing = (
        db.query(AdoptionDB)
        .filter(AdoptionDB.reservation_id == data.reservation_id)
        .first()
    )
    if existing:
        raise AdoptionAlreadyExistsError(
            f"Reservation {data.reservation_id} has already been converted to an adoption"
        )

    adoption_db = store.create_adoption(
        db,
        reservation_id=data.reservation_id,
        pet_id=pet_id,
        adopter_name=data.adopter_name,
        adopter_email=data.adopter_email,
    )
    adoption_out = AdoptionOut.model_validate(adoption_db)
    return ActionRecord.make("adoption", "process", adoption_out)
