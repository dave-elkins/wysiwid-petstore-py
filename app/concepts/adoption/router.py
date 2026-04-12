from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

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
    try:
        record = await engine.fire(
            db, "adoption", "process", actions.process, data=data
        )
    except actions.AdoptionAlreadyExistsError:
        raise HTTPException(
            status_code=409, detail="This pet has already been adopted"
        ) from None
    except PetNotAvailableForAdoptionError as e:
        raise HTTPException(status_code=409, detail=str(e)) from None

    return cast(AdoptionOut, record.payload)
