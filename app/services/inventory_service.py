from sqlalchemy.orm import Session

from app.concepts.pet.actions import mark_unavailable as pet_mark_unavailable
from app.concepts.pet.store import get_pet
from app.services.notification_service import NotificationService


class InventoryService:
    def __init__(self, db: Session | None = None) -> None:
        self._db = db
        self.notifications = NotificationService()

    @property
    def db(self) -> Session:
        return self._db

    def mark_unavailable(self, pet_id: str, reason: str) -> None:
        pet = get_pet(self.db, pet_id)
        if pet:
            pet_mark_unavailable(self.db, pet_id, reason=reason)
            self.notifications.send_waitlist_notification(pet_id=pet_id, reason=reason)
