from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from . import actions
from .models import PetIn, PetOut, PetStatus, PetStatusUpdate

router = APIRouter(prefix="/pets", tags=["pets"])


@router.post("/", response_model=PetOut, status_code=201)
def add_pet(data: PetIn, db: Session = Depends(get_db)) -> PetOut:
    record = actions.add(db, data)
    return cast(PetOut, record.payload)


@router.delete("/{pet_id}", status_code=204)
def remove_pet(pet_id: str, db: Session = Depends(get_db)) -> None:
    try:
        actions.remove(db, pet_id)
    except actions.PetNotFoundError:
        raise HTTPException(status_code=404, detail="Pet not found") from None


@router.patch("/{pet_id}/unavailable", response_model=PetOut)
async def mark_unavailable(
    pet_id: str, data: PetStatusUpdate, db: Session = Depends(get_db)
) -> PetOut:
    try:
        record = await actions.mark_unavailable(db, pet_id, data.reason)
    except actions.PetNotFoundError:
        raise HTTPException(status_code=404, detail="Pet not found") from None
    except actions.PetNotAvailableError:
        raise HTTPException(
            status_code=409, detail="Pet is already unavailable"
        ) from None

    return cast(PetOut, record.payload)


@router.patch("/{pet_id}/available", response_model=PetOut)
async def mark_available(pet_id: str, db: Session = Depends(get_db)) -> PetOut:
    try:
        record = await actions.mark_available(db, pet_id)
    except actions.PetNotFoundError:
        raise HTTPException(status_code=404, detail="Pet not found") from None

    return cast(PetOut, record.payload)


@router.get("/{pet_id}", response_model=PetOut)
def get_pet(pet_id: str, db: Session = Depends(get_db)) -> PetOut:
    try:
        return actions.get(db, pet_id)
    except actions.PetNotFoundError:
        raise HTTPException(status_code=404, detail="Pet not found") from None


@router.get("/", response_model=list[PetOut])
def list_pets(
    status: PetStatus | None = None, db: Session = Depends(get_db)
) -> list[PetOut]:
    return actions.list_all(db, status)
