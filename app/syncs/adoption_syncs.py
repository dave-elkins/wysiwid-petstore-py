from sqlalchemy.orm import Session

from app.concepts.notification import actions as notification_actions
from app.concepts.notification.models import NotificationIn
from app.concepts.pet import actions as pet_actions
from app.core import ActionRecord
from app.engine import engine


@engine.on("adoption", "process")
async def sync_mark_pet_unavailable(db: Session, record: ActionRecord) -> None:
    """When an adoption is processed, mark the pet as unavailable."""
    pet_id = record.payload.pet_id
    await pet_actions.mark_unavailable(db, pet_id, reason="adopted")


@engine.on("adoption", "process")
async def sync_send_adoption_confirmation(db: Session, record: ActionRecord) -> None:
    """When an adoption is processed, send a confirmation to the adopter."""
    notification_data = NotificationIn(
        recipient_email=record.payload.adopter_email,
        subject="Adoption confirmed!",
        body=f"Hi {record.payload.adopter_name}, your adoption has been confirmed.",
    )
    await notification_actions.send(db, notification_data)
