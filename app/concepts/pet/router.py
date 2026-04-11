from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import AdoptionResponse
from app.services.adoption_service import AdoptionService

from . import actions
from .models import PetIn, PetOut, PetStatus, PetStatusUpdate

router = APIRouter(prefix="/pets", tags=["pets"])


@router.post("/", response_model=PetOut, status_code=201)
def add_pet(data: PetIn, db: Session = Depends(get_db)):
    record = actions.add(db, data)
    return record.payload


@router.delete("/{pet_id}", status_code=204)
def remove_pet(pet_id: str, db: Session = Depends(get_db)):
    try:
        actions.remove(db, pet_id)
    except actions.PetNotFound:
        raise HTTPException(status_code=404, detail="Pet not found")


@router.patch("/{pet_id}/unavailable", response_model=PetOut)
def mark_unavailable(pet_id: str, data: PetStatusUpdate, db: Session = Depends(get_db)):
    try:
        record = actions.mark_unavailable(db, pet_id, data.reason)
        return record.payload
    except actions.PetNotFound:
        raise HTTPException(status_code=404, detail="Pet not found")
    except actions.PetNotAvailable:
        raise HTTPException(status_code=409, detail="Pet is already unavailable")


@router.patch("/{pet_id}/available", response_model=PetOut)
def mark_available(pet_id: str, db: Session = Depends(get_db)):
    try:
        record = actions.mark_available(db, pet_id)
        return record.payload
    except actions.PetNotFound:
        raise HTTPException(status_code=404, detail="Pet not found")


@router.post("/{pet_id}/adopt", response_model=AdoptionResponse)
def adopt_pet(
    pet_id: str,
    adopter_name: str,
    adopter_email: str,
    db: Session = Depends(get_db),
):
    service = AdoptionService(db=db)
    try:
        return service.process_adoption(
            pet_id=pet_id,
            adopter_name=adopter_name,
            adopter_email=adopter_email,
        )
    except ValueError as e:
        if "not found" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        if "already adopted" in str(e):
            raise HTTPException(status_code=409, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{pet_id}", response_model=PetOut)
def get_pet(pet_id: str, db: Session = Depends(get_db)):
    try:
        return actions.get(db, pet_id)
    except actions.PetNotFound:
        raise HTTPException(status_code=404, detail="Pet not found")


@router.get("/", response_model=list[PetOut])
def list_pets(status: PetStatus | None = None, db: Session = Depends(get_db)):
    return actions.list_all(db, status)
