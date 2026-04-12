from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import AdoptionIn, AdoptionOut


class AdoptionAlreadyExists(Exception):
    pass


async def process(db: Session, data: AdoptionIn) -> ActionRecord:
    """Record a pet adoption."""
    # Adoption's operational principle: one adoption per pet_id.
    # We enforce this here — not in the DB, not in Pet.
    existing = (
        db.query(store.AdoptionDB)
        .filter(store.AdoptionDB.pet_id == data.pet_id)
        .first()
    )
    if existing:
        raise AdoptionAlreadyExists(f"Pet {data.pet_id} has already been adopted")

    adoption_db = store.create_adoption(
        db,
        pet_id=data.pet_id,
        adopter_name=data.adopter_name,
        adopter_email=data.adopter_email,
    )
    adoption_out = AdoptionOut.model_validate(adoption_db)
    return ActionRecord.make("adoption", "process", adoption_out)
