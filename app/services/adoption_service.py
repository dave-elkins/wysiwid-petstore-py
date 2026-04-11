from sqlalchemy.orm import Session

from app.concepts.pet.actions import PetNotAvailable, PetNotFound, mark_unavailable
from app.concepts.pet.store import get_pet
from app.database import generate_id
from app.models import Adoption
from app.services.notification_service import NotificationService


class AdoptionService:
    def __init__(self, db: Session | None = None) -> None:
        self._db = db
        self.notifications = NotificationService()

    @property
    def db(self) -> Session:
        return self._db

    def process_adoption(
        self, pet_id: str, adopter_name: str, adopter_email: str
    ) -> Adoption:
        pet_db = get_pet(self.db, pet_id)
        if not pet_db:
            raise ValueError(f"Pet {pet_id} not found")
        if pet_db.status != "available":
            raise ValueError(f"Pet {pet_id} is already adopted")

        adoption = Adoption(
            id=generate_id(),
            pet_id=pet_id,
            adopter_name=adopter_name,
            adopter_email=adopter_email,
        )
        self.db.add(adoption)

        try:
            mark_unavailable(self.db, pet_id, reason=f"adopted by {adopter_name}")
        except (PetNotFound, PetNotAvailable):
            pass

        pet_name = pet_db.name
        self.notifications.send_adoption_confirmation(
            to=adopter_email, pet_name=pet_name
        )

        return adoption
