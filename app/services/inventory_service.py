from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Pet


class InventoryService:
    def __init__(self, db: Session | None = None) -> None:
        self._db = db

    @property
    def db(self) -> Session:
        if self._db is None:
            return SessionLocal()
        return self._db

    def mark_unavailable(self, pet_id: str, reason: str) -> None:
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        if pet:
            pet.available = False  # type: ignore[assignment]
            self.db.commit()
            from app.services.notification_service import NotificationService

            NotificationService().send_waitlist_notification(
                pet_id=pet_id, reason=reason
            )
