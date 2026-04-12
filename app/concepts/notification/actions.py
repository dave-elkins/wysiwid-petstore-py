from sqlalchemy.orm import Session

from app.core import ActionRecord

from . import store
from .models import NotificationIn, NotificationOut


async def send(db: Session, data: NotificationIn) -> ActionRecord:
    """Send a notification to a recipient."""
    notification_db = store.create_notification(
        db,
        recipient_email=data.recipient_email,
        subject=data.subject,
        body=data.body,
    )
    notification_out = NotificationOut.model_validate(notification_db)
    return ActionRecord.make("notification", "send", notification_out)
