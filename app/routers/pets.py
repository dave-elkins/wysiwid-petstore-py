from collections.abc import Generator
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import schemas
from app.database import SessionLocal, generate_id
from app.models import Adoption, Pet
from app.services.adoption_service import AdoptionService

router = APIRouter(prefix="/pets", tags=["pets"])


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


DBSession = Annotated[Session, Depends(get_db)]


def get_adoption_service(db: DBSession) -> AdoptionService:
    return AdoptionService(db=db)


AdoptionServiceDep = Annotated[AdoptionService, Depends(get_adoption_service)]


@router.get("", response_model=list[schemas.PetResponse])
def list_pets(db: DBSession) -> list[Pet]:
    return db.query(Pet).all()


@router.get("/{pet_id}", response_model=schemas.PetResponse)
def get_pet(pet_id: str, db: DBSession) -> Pet:
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
    return pet


@router.post("", response_model=schemas.PetResponse, status_code=201)
def create_pet(pet_create: schemas.PetCreate, db: DBSession) -> Pet:
    pet = Pet(
        id=generate_id(),
        name=pet_create.name,
        species=pet_create.species,
        available=True,
    )
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


@router.put("/{pet_id}", response_model=schemas.PetResponse)
def update_pet(pet_id: str, pet_update: schemas.PetUpdate, db: DBSession) -> Pet:
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
    if pet_update.name is not None:
        pet.name = pet_update.name  # type: ignore[assignment]
    if pet_update.species is not None:
        pet.species = pet_update.species  # type: ignore[assignment]
    if pet_update.available is not None:
        pet.available = pet_update.available  # type: ignore[assignment]
    db.commit()
    db.refresh(pet)
    return pet


@router.delete("/{pet_id}", status_code=204)
def delete_pet(pet_id: str, db: DBSession) -> None:
    pet = db.query(Pet).filter(Pet.id == pet_id).first()
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
    db.delete(pet)
    db.commit()


@router.post("/{pet_id}/adopt", response_model=schemas.AdoptionResponse)
def adopt_pet(
    pet_id: str, adoption: schemas.AdoptionRequest, service: AdoptionServiceDep
) -> Adoption:
    adoption_record = service.process_adoption(
        pet_id=pet_id,
        adopter_name=adoption.adopter_name,
        adopter_email=adoption.adopter_email,
    )
    return adoption_record
