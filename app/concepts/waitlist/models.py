from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class WaitlistEntryDB(Base):
    __tablename__ = "waitlist_entries"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    pet_id: Mapped[str] = mapped_column(String, nullable=False)
    customer_name: Mapped[str] = mapped_column(String, nullable=False)
    customer_email: Mapped[str] = mapped_column(String, nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class WaitlistIn(BaseModel):
    pet_id: str
    customer_name: str
    customer_email: str


class WaitlistOut(BaseModel):
    id: str
    pet_id: str
    customer_name: str
    customer_email: str
    joined_at: datetime

    model_config = {"from_attributes": True}
