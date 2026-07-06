from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.concepts.reservation import store as reservation_store
from app.database import get_db
from app.engine import engine
from app.syncs.adoption_syncs import PetNotAvailableForAdoptionError

from . import actions
from .models import AdoptionIn, AdoptionOut

router = APIRouter(prefix="/adoptions", tags=["adoptions"])


@router.post("/", response_model=AdoptionOut, status_code=201)
async def process_adoption(
    data: AdoptionIn, db: Session = Depends(get_db)
) -> AdoptionOut:
    reservation = reservation_store.get_reservation(db, data.reservation_id)
    if not reservation:
        raise HTTPException(
            status_code=404, detail=f"Reservation {data.reservation_id} not found"
        )

    try:
        record = await engine.fire(
            db,
            "adoption",
            "process",
            actions.process,
            data=data,
            pet_id=reservation.pet_id,
        )
    except actions.AdoptionAlreadyExistsError:
        raise HTTPException(
            status_code=409, detail="This reservation has already been converted to an adoption"
        ) from None
    except PetNotAvailableForAdoptionError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(AdoptionOut, record.payload)
