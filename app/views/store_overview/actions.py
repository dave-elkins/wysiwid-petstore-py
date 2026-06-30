from sqlalchemy.orm import Session

from app.concepts.adoption import store as adoption_store
from app.concepts.adoption.models import AdoptionOut
from app.concepts.appointments import store as appointment_store
from app.concepts.pet import store as pet_store
from app.concepts.pet.models import PetOut, PetStatus

from . import store as overview_store
from .models import StoreOverviewOut


async def refresh(db: Session) -> StoreOverviewOut:
    """Recompute the store overview from source concept stores and persist it."""
    available_pets = pet_store.get_all_pets(db, status=PetStatus.AVAILABLE)
    upcoming_appts = appointment_store.get_upcoming(db)
    recent_adoptions = adoption_store.get_recent(db, limit=5)

    available_pets_data = [
        PetOut.model_validate(p).model_dump(mode="json") for p in available_pets[:10]
    ]
    recent_adoptions_data = [
        AdoptionOut.model_validate(a).model_dump(mode="json") for a in recent_adoptions
    ]

    overview_db = overview_store.upsert_overview(
        db,
        available_pet_count=len(available_pets),
        upcoming_appointment_count=len(upcoming_appts),
        available_pets=available_pets_data,
        recent_adoptions=recent_adoptions_data,
    )

    return StoreOverviewOut.model_validate(overview_db)


async def get(db: Session) -> StoreOverviewOut | None:
    """Read the current materialized overview. No recomputation."""
    overview_db = overview_store.get_overview(db)
    if not overview_db:
        return None
    return StoreOverviewOut.model_validate(overview_db)
