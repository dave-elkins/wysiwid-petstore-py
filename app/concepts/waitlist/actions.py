from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import WaitlistIn, WaitlistOut


async def join(db: Session, data: WaitlistIn) -> ActionRecord:
    """Add a customer to the waitlist for a pet."""
    entry_db = store.create_entry(
        db,
        pet_id=data.pet_id,
        customer_name=data.customer_name,
        customer_email=data.customer_email,
    )
    entry_out = WaitlistOut.model_validate(entry_db)
    return ActionRecord.make("waitlist", "join", entry_out)
