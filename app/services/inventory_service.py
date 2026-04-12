from sqlalchemy.orm import Session

from app.concepts.pet.actions import mark_unavailable as pet_mark_unavailable
from app.concepts.pet.store import get_pet


class InventoryService:
    def __init__(self, db: Session | None = None) -> None:
        self._db = db

    @property
    def db(self) -> Session:
        return self._db

    async def mark_unavailable(self, pet_id: str, reason: str) -> None:
        pet = get_pet(self.db, pet_id)
        if pet:
            await pet_mark_unavailable(self.db, pet_id, reason=reason)
