import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .models import NotificationDB


def create_notification(
    db: Session, recipient_email: str, subject: str, body: str
) -> NotificationDB:
    notification = NotificationDB(
        id=str(uuid.uuid4()),
        recipient_email=recipient_email,
        subject=subject,
        body=body,
        sent_at=datetime.now(UTC),
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def get_notification(db: Session, notification_id: str) -> NotificationDB | None:
    return db.query(NotificationDB).filter(NotificationDB.id == notification_id).first()


def get_all_notifications(db: Session) -> list[NotificationDB]:
    return db.query(NotificationDB).all()
