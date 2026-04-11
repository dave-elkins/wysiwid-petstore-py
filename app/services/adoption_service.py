from sqlalchemy.orm import Session

from app.database import SessionLocal, generate_id
from app.models import Adoption, Pet
from app.services.notification_service import NotificationService


class AdoptionService:
    def __init__(self, db: Session | None = None) -> None:
        self._db = db
        self.notifications = NotificationService()

    @property
    def db(self) -> Session:
        if self._db is None:
            return SessionLocal()
        return self._db

    def process_adoption(
        self, pet_id: str, adopter_name: str, adopter_email: str
    ) -> Adoption:
        # Get the pet
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise ValueError(f"Pet {pet_id} not found")
        if not pet.available:
            raise ValueError(f"Pet {pet_id} is already adopted")

        # Create adoption record
        adoption = Adoption(
            id=generate_id(),
            pet_id=pet_id,
            adopter_name=adopter_name,
            adopter_email=adopter_email,
        )
        self.db.add(adoption)

        # Update inventory — AdoptionService directly mutates Pet state
        pet.available = False  # type: ignore[assignment]
        self.db.commit()

        # Send notification — AdoptionService directly calls NotificationService
        pet_name = str(pet.name)
        self.notifications.send_adoption_confirmation(
            to=adopter_email, pet_name=pet_name
        )

        return adoption
