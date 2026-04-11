import uuid

from sqlalchemy.orm import Session

from .models import PetDB, PetStatus


def create_pet(
    db: Session, name: str, species: str, breed: str | None, age_years: float | None
) -> PetDB:
    pet = PetDB(
        id=str(uuid.uuid4()),
        name=name,
        species=species,
        breed=breed,
        age_years=age_years,
        status=PetStatus.AVAILABLE.value,
    )
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


def get_pet(db: Session, pet_id: str) -> PetDB | None:
    return db.query(PetDB).filter(PetDB.id == pet_id).first()


def get_all_pets(db: Session, status: PetStatus | None = None) -> list[PetDB]:
    query = db.query(PetDB)
    if status:
        query = query.filter(PetDB.status == status.value)
    return query.all()


def set_pet_status(db: Session, pet_id: str, status: PetStatus) -> PetDB | None:
    pet = get_pet(db, pet_id)
    if pet:
        pet.status = status.value
        db.commit()
        db.refresh(pet)
    return pet


def delete_pet(db: Session, pet_id: str) -> bool:
    pet = get_pet(db, pet_id)
    if not pet:
        return False
    db.delete(pet)
    db.commit()
    return True
