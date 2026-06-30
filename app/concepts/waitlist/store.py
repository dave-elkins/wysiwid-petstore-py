import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .models import WaitlistEntryDB


def create_entry(
    db: Session, pet_id: str, customer_name: str, customer_email: str
) -> WaitlistEntryDB:
    entry = WaitlistEntryDB(
        id=str(uuid.uuid4()),
        pet_id=pet_id,
        customer_name=customer_name,
        customer_email=customer_email,
        joined_at=datetime.now(UTC),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


def get_all(db: Session) -> list[WaitlistEntryDB]:
    return db.query(WaitlistEntryDB).all()


def get_by_pet(db: Session, pet_id: str) -> list[WaitlistEntryDB]:
    return db.query(WaitlistEntryDB).filter(WaitlistEntryDB.pet_id == pet_id).all()
