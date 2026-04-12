from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class NotificationDB(Base):
    __tablename__ = "notifications"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    recipient_email: Mapped[str] = mapped_column(String, nullable=False)
    subject: Mapped[str] = mapped_column(String, nullable=False)
    body: Mapped[str] = mapped_column(String, nullable=False)
    sent_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class NotificationIn(BaseModel):
    recipient_email: str
    subject: str
    body: str


class NotificationOut(BaseModel):
    id: str
    recipient_email: str
    subject: str
    body: str
    sent_at: datetime

    model_config = {"from_attributes": True}
