import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .models import AdoptionDB


def create_adoption(
    db: Session,
    reservation_id: str,
    pet_id: str,
    adopter_name: str,
    adopter_email: str,
) -> AdoptionDB:
    adoption = AdoptionDB(
        id=str(uuid.uuid4()),
        reservation_id=reservation_id,
        pet_id=pet_id,
        adopter_name=adopter_name,
        adopter_email=adopter_email,
        adopted_at=datetime.now(UTC),
    )
    db.add(adoption)
    db.commit()
    db.refresh(adoption)
    return adoption


def get_adoption(db: Session, adoption_id: str) -> AdoptionDB | None:
    return db.query(AdoptionDB).filter(AdoptionDB.id == adoption_id).first()


def get_recent(db: Session, limit: int = 5) -> list[AdoptionDB]:
    return (
        db.query(AdoptionDB).order_by(AdoptionDB.adopted_at.desc()).limit(limit).all()
    )
